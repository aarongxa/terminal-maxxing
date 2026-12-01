#!/usr/bin/env python3
"""fanout.py - fast multi-account / multi-region lookups for the aws-* tools.

One process per few profiles, threads inside; each profile assumes its role
once. Much faster than one `aws` CLI process per profile x region x service.

  fanout.py JOB [--profiles a,b,...] [--regions r1,r2|all]

JOBs (TSV on stdout, first two columns = profile, account):
  ri   reserved EC2 / RDS / ElastiCache / OpenSearch / Redshift capacity
       id service region class count product offering start end state
  sp   Savings Plans
       id type state commitment/h payment term_years start end region family
Profiles that fail (no access, expired SSO...) go to stderr as
  profile<TAB>reason
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import sys

import ssl

import boto3
import botocore.httpsession
from botocore.config import Config

# Speed: botocore builds a TLS context per connection pool and urllib3 loads the
# CA bundle into it for every new connection (~0.3 s of CPU each, holding the
# GIL). Share one context per process and load each CA file into it once.
_ctx = None
_orig_ctx = botocore.httpsession.create_urllib3_context


def _shared_context(*a, **kw):
    global _ctx
    if _ctx is None:
        _ctx = _orig_ctx(*a, **kw)
    return _ctx


_loaded = set()
_orig_load = ssl.SSLContext.load_verify_locations


def _load_once(self, cafile=None, capath=None, cadata=None):
    key = (id(self), cafile, capath, cadata if isinstance(cadata, str) else None)
    if key in _loaded:
        return None
    _loaded.add(key)
    return _orig_load(self, cafile, capath, cadata)


botocore.httpsession.create_urllib3_context = _shared_context
ssl.SSLContext.load_verify_locations = _load_once

CFG = Config(retries={"max_attempts": 3, "mode": "standard"},
             connect_timeout=5, read_timeout=30)
ALL_REGIONS = ("us-east-1 us-east-2 us-west-1 us-west-2 ca-central-1 sa-east-1 "
               "eu-west-1 eu-west-2 eu-west-3 eu-central-1 eu-north-1 "
               "ap-south-1 ap-southeast-1 ap-southeast-2 ap-northeast-1 "
               "ap-northeast-2 ap-northeast-3").split()


def short(e):
    s = str(e).replace("\n", " ").replace("\t", " ")
    return s[:160]


def iso(v):
    if v is None or v == "":
        return "-"
    if isinstance(v, (int, float)):
        v = dt.datetime.fromtimestamp(v, dt.timezone.utc)
    if isinstance(v, dt.datetime):
        if v.tzinfo is None:
            v = v.replace(tzinfo=dt.timezone.utc)
        return v.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return str(v)


def plus_seconds(start, seconds):
    if not start or not seconds:
        return None
    return start + dt.timedelta(seconds=int(seconds))


# --- per service/region collectors: (client, region) -> list of row tuples ---
def ri_ec2(c, r):
    out = []
    resp = c.describe_reserved_instances(
        Filters=[{"Name": "state", "Values": ["active", "payment-pending"]}])
    for x in resp.get("ReservedInstances", []):
        out.append((x["ReservedInstancesId"], "EC2", r, x.get("InstanceType"),
                    x.get("InstanceCount"), x.get("ProductDescription"),
                    x.get("OfferingType"), iso(x.get("Start")), iso(x.get("End")),
                    x.get("State")))
    return out


def ri_rds(c, r):
    out = []
    for page in c.get_paginator("describe_reserved_db_instances").paginate():
        for x in page.get("ReservedDBInstances", []):
            if x.get("State") not in ("active", "payment-pending"):
                continue
            prod = x.get("ProductDescription", "") + (" multi-AZ" if x.get("MultiAZ") else "")
            out.append((x["ReservedDBInstanceId"], "RDS", r, x.get("DBInstanceClass"),
                        x.get("DBInstanceCount"), prod, x.get("OfferingType"),
                        iso(x.get("StartTime")),
                        iso(plus_seconds(x.get("StartTime"), x.get("Duration"))),
                        x.get("State")))
    return out


def ri_elasticache(c, r):
    out = []
    for page in c.get_paginator("describe_reserved_cache_nodes").paginate():
        for x in page.get("ReservedCacheNodes", []):
            if x.get("State") not in ("active", "payment-pending"):
                continue
            out.append((x["ReservedCacheNodeId"], "ElastiCache", r, x.get("CacheNodeType"),
                        x.get("CacheNodeCount"), x.get("ProductDescription"),
                        x.get("OfferingType"), iso(x.get("StartTime")),
                        iso(plus_seconds(x.get("StartTime"), x.get("Duration"))),
                        x.get("State")))
    return out


def ri_opensearch(c, r):
    out = []
    for x in c.describe_reserved_instances().get("ReservedInstances", []):
        if x.get("State") not in ("active", "payment-pending"):
            continue
        out.append((x.get("ReservedInstanceId"), "OpenSearch", r, x.get("InstanceType"),
                    x.get("InstanceCount"), "OpenSearch", x.get("PaymentOption"),
                    iso(x.get("StartTime")),
                    iso(plus_seconds(x.get("StartTime"), x.get("Duration"))),
                    x.get("State")))
    return out


def ri_redshift(c, r):
    out = []
    for x in c.describe_reserved_nodes().get("ReservedNodes", []):
        if x.get("State") not in ("active", "payment-pending"):
            continue
        out.append((x.get("ReservedNodeId"), "Redshift", r, x.get("NodeType"),
                    x.get("NodeCount"), "Redshift", x.get("OfferingType"),
                    iso(x.get("StartTime")),
                    iso(plus_seconds(x.get("StartTime"), x.get("Duration"))),
                    x.get("State")))
    return out


RI_SERVICES = {"ec2": ri_ec2, "rds": ri_rds, "elasticache": ri_elasticache,
               "opensearch": ri_opensearch, "redshift": ri_redshift}


def sp_all(c, _r):
    out = []
    resp = c.describe_savings_plans(states=["active", "queued", "payment-pending"])
    for x in resp.get("savingsPlans", []):
        years = int(x.get("termDurationInSeconds", 0) or 0) // 31536000
        out.append((x.get("savingsPlanId"), x.get("savingsPlanType"), x.get("state"),
                    x.get("commitment"), x.get("paymentOption"), years,
                    x.get("start"), x.get("end"), x.get("region") or "-",
                    x.get("ec2InstanceFamily") or "-"))
    return out


def run_profile(profile, job, regions, services):
    """Returns (rows, errors). Rows are prefixed with profile, account."""
    try:
        s = boto3.Session(profile_name=profile)
        acct = s.client("sts", region_name="us-east-1", config=CFG).get_caller_identity()["Account"]
    except Exception as e:  # noqa: BLE001 - report any failure per profile
        return [], [(profile, short(e))]
    if job == "sp":
        tasks = [("savingsplans", "us-east-1", sp_all)]
    else:
        tasks = [(svc, r, RI_SERVICES[svc]) for r in regions for svc in services]
    clients = {}
    for svc, r, _ in tasks:  # client creation is not thread-safe on one session
        clients[(svc, r)] = s.client(svc, region_name=r, config=CFG)
    rows, errs = [], []

    def one(t):
        svc, r, fn = t
        try:
            return fn(clients[(svc, r)], r), None
        except Exception as e:  # noqa: BLE001
            msg = short(e)
            # regions that are not enabled / services not offered there: ignore
            if any(k in msg for k in ("AuthFailure", "not able to validate", "UnrecognizedClient",
                                      "Could not connect", "InvalidClientTokenId", "OptInRequired")):
                return [], None
            return [], f"{svc}@{r}: {msg}"

    with cf.ThreadPoolExecutor(max_workers=48) as ex:
        for got, err in ex.map(one, tasks):
            rows.extend((profile, acct) + tuple(got_row) for got_row in got)
            if err:
                errs.append((profile, err))
    return rows, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["ri", "sp"])
    ap.add_argument("--profiles", required=True)
    ap.add_argument("--regions", default="all")
    ap.add_argument("--services", default="ec2,rds,elasticache,opensearch,redshift")
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    profiles = [p for p in a.profiles.split(",") if p]
    regions = ALL_REGIONS if a.regions == "all" else [r for r in a.regions.split(",") if r]
    services = [s for s in a.services.split(",") if s in RI_SERVICES]

    def emit(rows, errs):
        for row in rows:
            print("\t".join("-" if v is None or v == "" else str(v).replace("\t", " ") for v in row))
        for p, e in errs:
            print(f"{p}\t{e}", file=sys.stderr)
        sys.stdout.flush()

    if len(profiles) == 1:
        emit(*run_profile(profiles[0], a.job, regions, services))
        return
    # processes, so model loading / client creation runs on every core
    with cf.ProcessPoolExecutor(max_workers=max(1, a.procs)) as ex:
        futs = [ex.submit(run_profile, p, a.job, regions, services) for p in profiles]
        for f in cf.as_completed(futs):
            emit(*f.result())


if __name__ == "__main__":
    main()
