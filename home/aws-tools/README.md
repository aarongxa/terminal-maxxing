# aws-tools

AWS lookups built for **tmux + fzf + asp/asr**. Every tool is an fzf picker with
a live preview. Each one also prints a plain table when you pipe it or pass `-l`.
`aws-menu`, bound to **Alt+a** in tmux, puts all of them in one searchable menu.

These replace the scripts in `legacy/`, the old `aws-scripts` repo.

## Quick start

```bash
asp                 # pick a profile/region as usual (tmux status bar shows it)
# then press Alt+a in tmux, type what you want: "instance type", "cost", "guard", "reset password"...
aws-ec2             # or run a tool directly
aws-cost | less     # piped = plain table
aws-cost ri -A      # reservations in every account (profiles checked in parallel)
aws-each -g '*-admin' -- aws-elb unused   # any report across many accounts
```

## Tools

| Command | What you can look up | Sub-commands / flags |
|---|---|---|
| `aws-menu` | everything below, searchable | ctrl-w new window · ctrl-p profile · ctrl-g region |
| `aws-ec2` | instance type, vCPU/RAM, VPC/subnet, AMI, SGs, IAM role, on-demand $/month | `cost` `volumes [-u]` `eips` `amis` `type T` `-a` |
| `aws-vpc` | VPCs: subnets, route tables, IGW/NAT, peering, TGW, endpoints | `subnets` `sg` `ip <IP>` `vpn` (tunnel status) `tgw` (routes) `nat` `endpoints` `flowlogs` `peering` |
| `aws-cost` | Cost Explorer by service: MTD, projected, last 2 months, usage-type drill-down; RIs and Savings Plans across every account | `daily [N]` `accounts` `tag KEY` `forecast` `sp [-A]` `ri [-A]` `budgets` `anomalies` |
| `aws-trail` | CloudTrail event history with a full event preview | `-u USER` `-k AKIA…` `-e EVENT` `-s SERVICE` `-R RESOURCE` `-H HOURS` `-w` `-E` `-S` `-o` |
| `aws-guardduty` | findings, worst first; archive selected | `-A` all regions · `-a` archived · `-m SEV` |
| `aws-iam` | users: console, MFA, password/key age, last activity | `reset [USER]` `stale [-d N]` `roles` `whoami` |
| `aws-ecs` | clusters → services → tasks; logs, ECS Exec shell, force deploy | `aws-ecs CLUSTER` |
| `aws-elb` | ALB/NLB/Classic: listeners, rules, target groups + health | `unused [-A]` `tg` |
| `aws-rds` | instances + Aurora clusters: endpoint, class, backups, maintenance, events, logs | `snapshots` `endpoints` `ri` |
| `aws-secrets` | Secrets Manager metadata; reveal/copy only when you ask | `params [PATH]` (SSM) · `get NAME` |
| `aws-logs` | CloudWatch log groups: tail, follow, search | `search PATTERN [-s 1h]` `tail GROUP [-f]` |
| `aws-s3` | buckets: region, size, objects, ~$/month by storage class, versioning, encryption, public access, lifecycle | `sizes` `expire BUCKET [DAYS]` `-f` refresh |
| `aws-r53` | hosted zones → records | `ZONE_ID or domain` · `find NAME` · `test NAME [TYPE]` · `health` · `domains` · `resolver` |
| `aws-cloudfront` | distributions: aliases, origins (OAC/OAI), behaviours/policies/functions, WAF, logging, cert expiry; invalidate and wait | `certs` `functions` `invalidate ID PATHS…` |
| `aws-eks` | clusters: version, standard/extended support end, endpoint access, node groups, add-ons (and newer versions), upgrade insights | `nodegroups [CLUSTER]` `addons CLUSTER` `kubeconfig CLUSTER` `upgrade` |
| `aws-lambda` | functions: runtime + deprecation, memory, timeout, triggers, 24h invocations/errors/p95 | `runtimes` `errors` `logs FN [-f] [-s 1h]` |
| `aws-ecr` | repositories: images, size, last push/pull, scan on push, lifecycle; image scan findings | `images REPO` `scan REPO:TAG` `login` |
| `aws-sfn` | Step Functions: last run, failures in 24h, executions with input/output/error | `executions NAME` `failed [HOURS]` |
| `aws-events` | EventBridge rules on every bus (schedule or pattern, targets), Scheduler schedules | `schedules` |
| `aws-acm` | certificates: expiry and days left, renewal, type, in use, SANs, validation records | `-A` every region · `expiring [DAYS]` |
| `aws-waf` | WAFv2 web ACLs (regional + CloudFront): rules, default action, protected resources, blocked requests | `ipsets` |
| `aws-apigw` | REST and HTTP/WebSocket APIs: stages, logging, throttling, WAF, routes, invoke URL | `domains` (cert expiry + mappings) |
| `aws-dynamodb` | tables: billing mode, items, size, GSIs, PITR, TTL, deletion protection, ~storage $/month, 24h consumed vs provisioned, auto scaling | `backups` |
| `aws-elasticache` | Redis/Valkey/Memcached groups + clusters: node type, shards, encryption, endpoints; events, snapshots | `endpoints` |
| `aws-sqs` | queues: visible / in-flight / delayed, oldest message age, DLQ links, FIFO, encryption | `dlq` |
| `aws-sns` | topics: confirmed/pending subscriptions, encryption, delivery policy, access policy | `subs` |
| `aws-ses` | SES identities: verified, DKIM, MAIL FROM, sending paused, config set; preview checks the DKIM / MAIL FROM / SPF / DMARC records live with dig | `-A` all regions · `account [-A]` (sandbox, quota, probation) · `stats [DAYS]` (bounce / complaint % vs thresholds) · `suppressed` · `configsets` |
| `aws-efs` | file systems: size per storage class, ~$/month, modes, mount targets + IPs, access points, lifecycle, backups | |
| `aws-opensearch` | domains: version, data/master nodes, storage + free %, cluster health, VPC/public, encryption, software updates | |
| `aws-kms` | customer keys: aliases, state, rotation, pending deletion, key policy principals, grants | `all` |
| `aws-backup` | AWS Backup jobs (failed in red), plans + selections, vaults, recovery points | `jobs [H]` `failed [H]` `copy [H]` `restore [H]` `plans` `vaults` `points VAULT` |
| `aws-audit` | security posture checklist: root MFA/keys, password policy, users without MFA, old/unused keys, CloudTrail, GuardDuty in every region, Security Hub/Config/Access Analyzer, S3 public access, EBS/RDS encryption, public RDS, open SGs, IMDSv1, default VPC | `-A` all regions · `-o` save report |
| `aws-security` | Security Hub, Access Analyzer, Config and Inspector findings in one list | `hub` `analyzer` `config` `inspector` `-m SEV` |
| `aws-ssm` | SSM managed instances: ping, agent version (old flagged), patch state; shell in a new window | `patches` `commands [HOURS]` `sessions` `run` `update-agent` |
| `aws-asg` | Auto Scaling groups: min/desired/max, in service, launch template (launch config flagged legacy), instances, activities, policies, schedules | `activities [ASG]` |
| `aws-alarms` | CloudWatch alarms: state (ALARM first), metric, condition, actions, SNS targets, history | `-a` `nodata` `noactions` `history [HOURS]` |
| `aws-cfn` | CloudFormation stacks: status, drift, parameters, outputs, events, resources | `failed` `exports` `drift STACK` |
| `aws-health` | AWS Health events (or EC2 scheduled events + RDS pending maintenance without Business support); quotas; Trusted Advisor | `-A` `quotas` `advisor` |
| `aws-rightsize` | Compute Optimizer: over/under-provisioned and idle resources, $/month saved | `ec2` `ebs` `lambda` `asg` `ecs` `rds` `idle` `all` `-n` |
| `aws-whoami` | identity, account alias | `accounts` (every profile) · `support` (support plan) |
| `aws-each` | run any command once per profile | `-g GLOB` `-r REGION` `-j N` `--` |

Every tool takes `-h`. Common flags are `-p PROFILE`, `-r REGION` and `-l` for a plain table.

### Keys in every picker

| Key | Action |
|---|---|
| `enter` | details, or drill down |
| `?` | toggle the preview · `ctrl-/` cycles the preview position |
| `ctrl-r` | refresh from AWS |
| `ctrl-y` | copy the id (or the endpoint, DNS name or value) to the tmux buffer and the local clipboard |
| `tab` | mark several rows, where the tool supports it |
| `esc` | go back a level, then back to the menu |

Tool-specific keys are listed in each picker's header.

## How it fits the rest of the setup

- **Profile and region.**
  - The tools use `$AWS_PROFILE`/`$AWS_REGION`. If those are unset, they use what `asp`/`asr` published to tmux, which the status bar shows.
  - If neither is set, they run `asp` for you, the same way `GetInstances` does.
- **Connecting.**
  - `aws-ec2` → `ctrl-o` uses gotoaws/SSM for profiles listed in `~/.config/ec2-fzf/ssm-profiles` (prod_acct), and ssh otherwise.
  - Alt+i (`ec2-fzf`) is still the main connect picker.
- **Windows.** Things that keep running open in a new tmux window that keeps the profile/region: `aws logs tail --follow`, ECS Exec shells.
- **Colours.** Dracula, matching tmux, Neovim and lazygit.
- **Caches.**
  - Pricing API results are cached for 30 days in `~/.cache/aws-tools`.
  - Cost Explorer results are cached for 6 hours, because each Cost Explorer request costs $0.01. Use `ctrl-r` or `aws-cost -f` to refresh.
- **Reports.** `aws-trail -o` and `aws-audit -o` writes to `~/aws-reports/`.
- **Speed.**
  - Bulk lookups use one batched call instead of one call per item. For example, S3 sizes come from a single CloudWatch query per region.
  - Where many calls are unavoidable, a small boto3 helper makes them in parallel. `lib/fanout.py` does this for RIs and Savings Plans across accounts, and some tools carry their own.
  - S3 sizes are cached for 6 hours and RI/Savings Plan results for 12 hours.
  - `AWS_TOOLS_PROFILES=regex` limits which profiles `-A` checks.

## Changes that write to AWS

Every one of these asks first. The `aws-eks` and `aws-ecr` rows change only local files (kubeconfig, docker credentials). The ones marked "typed" make you type the name to confirm.

| Tool | Action |
|---|---|
| `aws-iam` | reset/create a console password, de/activate access keys, delete a key (typed), disable a user (typed). It never deletes users. |
| `aws-guardduty` | archive findings |
| `aws-ecs` | force a new deployment |
| `aws-ec2 volumes` | delete an **unattached** volume (typed) |
| `aws-cloudfront` | distributions: aliases, origins (OAC/OAI), behaviours/policies/functions, WAF, logging, cert expiry; invalidate and wait | `certs` `functions` `invalidate ID PATHS…` |
| `aws-s3 expire` | replace a bucket's lifecycle with "delete objects after N days" (typed) |
| `aws-eks` | `kubeconfig` / ctrl-k: update-kubeconfig changes ~/.kube/config and switches context (asks first; local only) |
| `aws-ecr` | `login`: docker login (stores a docker credential locally) |
| `aws-sqs` | purge a queue, ctrl-x (typed) |
| `aws-ses suppressed` | ctrl-x removes the marked addresses from the account suppression list (asks first) |
| `aws-security` | archive Access Analyzer findings (ctrl-x, asks first) |
| `aws-ssm` | Run Command: `run` / ctrl-x (AWS-RunShellScript) and `update-agent` (AWS-UpdateSSMAgent) (typed: `run`) |
| `aws-asg` | set desired capacity (ctrl-s, within min..max, asks first); start instance refresh (ctrl-i, typed) |
| `aws-alarms` | ctrl-d disables or enables an alarm's actions |
| `aws-cfn` | `drift STACK` / ctrl-d starts drift detection (changes nothing, but it starts an operation) |

## Where the old scripts went

| legacy/ | now |
|---|---|
| ec2-describe-region(.sh/-csv), list-volumes-region, get-elasticips, aws-helper-commands | `aws-ec2`, `aws-ec2 volumes`, `aws-ec2 eips`, `aws-ec2 -l > file` |
| active-ami-finder, ami-inventory-check | `aws-ec2 amis` |
| vpc-info | `aws-vpc` |
| get-rds-endpoints | `aws-rds endpoints` |
| rds-reservations-status, savings-plan-status, savings-plan-utilization-report | `aws-cost ri -A`, `aws-cost sp -A` (every account), `aws-cost sp` (utilisation) |
| unused-elbs | `aws-elb unused [-A]` |
| get-guardduty-findings | `aws-guardduty` |
| analyze_cloudtrail | `aws-trail -k AKIA… -H 2160 -S -o` |
| iam-get-lastaccessed, iam-status-report.py | `aws-iam`, `aws-iam stale` (credential report, much faster) |
| reset-iam-pw | `aws-iam reset` (random password, must change at next sign-in) |
| cloudwatch-logs-search, cloudwatch-log-streams | `aws-logs search`, `aws-logs` → ctrl-t |
| ubuntu-update-ssm-agent | `aws-ssm update-agent` (Run Command AWS-UpdateSSMAgent) |
| s3-get-monthly-and-size, set-s3-lifecycle-policy | `aws-s3 sizes`, `aws-s3 expire` |
| r53-get-records | `aws-r53` |
| invalidate-cloudfront-cache | `aws-cloudfront invalidate` |
| getaccountname, aws-support-check | `aws-whoami`, `aws-whoami support` |

These were left in `legacy/` unchanged:

| Script | Why it stays as it is |
|---|---|
| bill-breakdown | parses a PDF bill, not the AWS API |
| generate-ansible-aws-inventory | specific to one cluster |
| cleanup-awsconfig | edits `~/.aws/config` |
| setup-bashrc | superseded by `~/.bashrc` |

## Requirements

- aws-cli v2, jq ≥ 1.6, fzf ≥ 0.48, python3 with boto3 (multi-account and bulk lookups)
- kubectl (and optionally k9s) for `aws-eks`; docker for `aws-ecr login`
- tmux, for windows, popups and the clipboard
- session-manager-plugin, for ECS Exec and gotoaws
- `dig`, optional (Route 53 `ctrl-d`)
