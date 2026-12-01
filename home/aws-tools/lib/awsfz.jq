# jq helpers for the aws-* tools (jq 1.6 compatible). Used via jqf in awsfz.sh.

# Tag value from AWS-style [{Key,Value}] or ECS-style [{key,value}] lists
def tag(k): ((.Tags // .tags // .TagList // []) | map(select((.Key // .key) == k)) | .[0] | (.Value // .value)) // "";
def name: tag("Name") | if . == "" then "-" else . end;

# Make a value safe for a TSV cell
def cell: if . == null or . == "" then "-" else (tostring | gsub("[\t\n\r]"; " ")) end;

# "2024-05-01T10:20:30.000Z" → "2024-05-01 10:20"
def d: if . == null or . == "" then "-" else (tostring | .[0:16] | sub("T"; " ")) end;
def day: if . == null or . == "" then "-" else (tostring | .[0:10]) end;

# Whole days since an ISO date (null when unknown)
def days:
  if . == null or (type == "string" and (. == "" or . == "N/A" or . == "no_information"
       or . == "not_supported" or . == "-")) then null
  elif type == "number" then ((now - (if . > 100000000000 then . / 1000 else . end)) / 86400 | floor)
  else ((now - (.[0:19] + "Z" | fromdateiso8601)) / 86400 | floor) end;
def ago: days | if . == null then "-" elif . == 0 then "today" else "\(.)d" end;
def until_days: if . == null or . == "" then null else (((.[0:19] + "Z" | fromdateiso8601) - now) / 86400 | floor) end;

# Human bytes
def hb:
  if . == null then "-"
  elif . >= 1099511627776 then "\(. / 1099511627776 * 10 | floor / 10)T"
  elif . >= 1073741824 then "\(. / 1073741824 * 10 | floor / 10)G"
  elif . >= 1048576 then "\(. / 1048576 * 10 | floor / 10)M"
  elif . >= 1024 then "\(. / 1024 | floor)K"
  else "\(.)B" end;

# Money with 2 decimals: 12.3456 → "12.35"
def money: (. // 0 | tonumber) as $n | ($n * 100 + 0.5 | floor) as $c
  | "\($c / 100 | floor).\(($c % 100) | tostring | if length == 1 then "0" + . else . end)";

def pad(n): tostring | . + ([range(0; n - length)] | map(" ") | join(""));
def lpad(n): tostring | ([range(0; n - length)] | map(" ") | join("")) + .;

# Colours (Dracula)
def c(code): "\u001b[" + code + "m" + . + "\u001b[0m";
def cyan: c("38;2;\($ENV.TM_CYAN_RGB // "139;233;253")");   def pink: c("38;2;\($ENV.TM_PINK_RGB // "255;121;198")");
def green: c("38;2;\($ENV.TM_GREEN_RGB // "80;250;123")");   def yellow: c("38;2;\($ENV.TM_YELLOW_RGB // "241;250;140")");
def orange: c("38;2;\($ENV.TM_ORANGE_RGB // "255;184;108")"); def red: c("38;2;\($ENV.TM_RED_RGB // "255;85;85")");
def dim: c("38;2;\($ENV.TM_COMMENT_RGB // "98;114;164")");     def purple: c("38;2;\($ENV.TM_PURPLE_RGB // "189;147;249")");

# Colour a state word
def st:
  (tostring) as $s | ($s | ascii_downcase) as $l
  | if ($l | test("^(running|available|active|in-use|completed|enabled|issued|healthy|ok|in_sync|steady|insync|deployed|true|yes|primary)$")) then $s | green
    elif ($l | test("^(stopped|failed|deleted|deleting|error|unhealthy|inactive|terminated|expired|false|no|draining|impaired|critical|high)$")) then $s | red
    elif ($l | test("^(pending|stopping|creating|modifying|backing-up|provisioning|in_progress|inprogress|updating|rebooting|medium|warn|warning|unused)$")) then $s | orange
    else $s end;

# Scalars/arrays/objects → one readable line
def flat:
  if type == "object" then (to_entries | map("\(.key)=\(.value | if type == "string" then . else tojson end)") | join("  "))
  elif type == "array" then (map(if type == "object" or type == "array" then flat else tostring end) | join(", "))
  elif . == null then "-"
  else tostring end;

# Object → aligned, coloured "key  value" lines; nested values indented
def kv:
  to_entries[] | .key as $k | .value as $v
  | if ($v | type) == "array" and ($v | length) > 0 and (($v[0] | type) == "object") then
      ($k | cyan), ($v[] | "    " + flat)
    elif ($v | type) == "object" and ($v | length) > 0 then
      ($k | cyan), ($v | to_entries[] | "    \(.key | pad(22) | dim) \(.value | flat)")
    else
      "\($k | pad(20) | cyan) \($v | if type == "array" then flat elif . == null or . == "" then "-" else tostring end)"
    end;
