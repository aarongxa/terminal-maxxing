# AWS shell add-ons (Bash & Zsh)
# fzf and tmux integration for AWS profile / region selection
# 20250520 - Integrated fzf for profile/region selection, updated tmux title bar support
# 20250520 - Added automatic region prompt in asp, added space in PS1
# 20250520 - Used tmux environment variables and PROMPT_COMMAND for status bar updates

# Set AWS_CONFIG_FILE with fallback to shared config if present
if [ -f "$HOME/.aws/config" ]; then
    export AWS_CONFIG_FILE="$HOME/.aws/config"
elif [ -f "/opt/shared/etc/aws/shared_config" ]; then
    export AWS_CONFIG_FILE="/opt/shared/etc/aws/shared_config"
    echo "Using shared config file: $AWS_CONFIG_FILE"
else
    export AWS_CONFIG_FILE="${AWS_CONFIG_FILE:-$HOME/.aws/config}"
fi

if [[ -z "${AWS_CONFIG_FILE}" ]]; then
    export CONFIGPATH="$(eval echo ~/.aws/config)"
else
    export CONFIGPATH=$AWS_CONFIG_FILE
fi

# Function to display shared config usage
aws_use_shared() {
    echo -e "The AWS Profile Selector supports a shared .aws/config file.\n"
    echo -e "Setup [base-user] in your .aws/credentials file like:\n"
    echo -e "[base-user]\naws_access_key_id = AKIAXXXXXXXXXXXXXXX\naws_secret_access_key = Os1XXXXXXXXXXXXXXXXXXXXX\n"
    echo -e "Add to your .bashrc before sourcing this script:\n"
    echo -e "export AWS_CONFIG_FILE=/etc/aws/shared-config\n"
    echo -e "Logout to use the shared AWS config file.\n"
}

# Function to display AWS profile and region in prompt
aws_prompt_info() {
    local profile_display=""
    local region_display=""
    [[ -n $AWS_PROFILE ]] && profile_display="[$AWS_PROFILE]"
    [[ -n $AWS_REGION ]] && region_display="[$AWS_REGION]"
    echo -n "$profile_display$region_display"
}

# Function to update tmux environment variables (memoized: 0 forks when unchanged)
update_tmux_status() {
    [ -n "${TMUX:-}" ] || return 0
    local p="${AWS_PROFILE:-}" r="${AWS_REGION:-}"
    if [ "$p" = "${_TM_LAST_AWS_PROFILE-__unset__}" ] && [ "$r" = "${_TM_LAST_AWS_REGION-__unset__}" ]; then
        return 0
    fi
    _TM_LAST_AWS_PROFILE="$p"
    _TM_LAST_AWS_REGION="$r"
    tmux set-environment -g AWS_PROFILE_STATUS "$p" \; \
         set-environment -g AWS_REGION_STATUS "$r" \; \
         refresh-client -S 2>/dev/null || true
}

# Hook tmux status updates before each prompt (Zsh and Bash)
if [ -n "${ZSH_VERSION:-}" ]; then
    autoload -Uz add-zsh-hook 2>/dev/null && add-zsh-hook precmd update_tmux_status
elif [ -z "${PROMPT_COMMAND:-}" ]; then
    PROMPT_COMMAND="update_tmux_status"
else
    PROMPT_COMMAND="update_tmux_status; $PROMPT_COMMAND"
fi

# Alias to clear AWS profile and region
alias clearprofile='export AWS_PROFILE=; export AWS_REGION=; export AWS_DEFAULT_REGION=; update_tmux_status'

# Set AWS profile
setprofile() {
    if grep -q "\[profile $1[[:space:]]*\]" "$CONFIGPATH"; then
        export AWS_PROFILE=$1
        update_tmux_status
    else
        echo "Invalid profile name"
        return 1
    fi
}

# Set AWS region
setregion() {
    export AWS_REGION=$1
    export AWS_DEFAULT_REGION=$AWS_REGION
    update_tmux_status
}

# Get AWS profiles from config
getAWSProfiles() {
    export AWSProfiles=$(awk '
        /^\[profile[ \t]+/ {
            sub(/^\[profile[ \t]+/, "", $0);
            sub(/\]$/, "", $0);
            print $0
        }
    ' "$CONFIGPATH" | awk 'NF' | sort -u)
}


# Select AWS profile using fzf and prompt for region if not set
# Default region of a profile from ~/.aws/config (awk: ~0.5s faster than
# `aws configure get`). Prints nothing if the profile has no region line.
profileRegion() {
    awk -v want="[profile $1]" '
        /^\[/ { inp = ($0 == want) ; next }
        inp && $1 == "region" { sub(/^[^=]*=[ \t]*/, ""); sub(/[ \t]+$/, ""); print; exit }
    ' "${CONFIGPATH:-$HOME/.aws/config}"
}

asp() {
    if ! command -v fzf >/dev/null 2>&1; then
        echo "fzf is not installed. Please install fzf to use this function."
        return 1
    fi
    getAWSProfiles
    if [[ -z "$AWSProfiles" ]]; then
        echo "No AWS profiles found in $CONFIGPATH"
        return 1
    fi
    local selected_profile
    selected_profile=$(echo "$AWSProfiles" | tr ' ' '\n' | \
        fzf --prompt="Select AWS Profile: " \
            --height=60% \
            --layout=reverse \
            --border \
            --margin=20%,5,10%,2)
            
    if [[ -n "$selected_profile" ]]; then
        echo "$selected_profile has been selected"
        setprofile "$selected_profile" || return 1
        # Profile has `region = ...` in ~/.aws/config? Switch to it (env vars
        # would otherwise override it with the previous profile's region).
        local profile_region
        profile_region=$(profileRegion "$selected_profile")
        if [[ -n "$profile_region" ]]; then
            setregion "$profile_region"
            echo "Region: $profile_region (profile default — 'asr' to change)"
        elif [[ -z "$AWS_REGION" ]]; then
            echo "No region set. Please select a region."
            asr
        else
            echo "Current region: $AWS_REGION"
            echo "You can run 'asr' to change your region."
        fi
    else
        echo "No profile selected"
    fi
}

# Get AWS regions
getAWSRegions() {
    export AWSRegions=$(aws ec2 describe-regions --region us-east-1 --query "Regions[].{Name:RegionName}" --output text 2>/dev/null | sort | tr '\n' ' ')
    # No profile yet (base IAM user can't DescribeRegions) or no network: use the usual list
    if [[ -z "${AWSRegions// /}" ]]; then
        export AWSRegions="us-east-1 us-east-2 us-west-1 us-west-2 ca-central-1 sa-east-1 eu-west-1 eu-west-2 eu-west-3 eu-central-1 eu-north-1 ap-south-1 ap-southeast-1 ap-southeast-2 ap-northeast-1 ap-northeast-2 ap-northeast-3"
    fi
}

# Select AWS region using fzf
asr() {
    if ! command -v fzf >/dev/null 2>&1; then
        echo "fzf is not installed. Please install fzf to use this function."
        return 1
    fi
    getAWSRegions
    if [[ -z "$AWSRegions" ]]; then
        echo "Unable to retrieve AWS regions"
        return 1
    fi
    local selected_region
    selected_region=$(echo "$AWSRegions" | tr ' ' '\n' | fzf --prompt="Select AWS Region: " --height=40% --layout=reverse)
    if [[ -n "$selected_region" ]]; then
        echo "$selected_region has been selected"
        setregion "$selected_region"
    else
        echo "No region selected"
    fi
}

# Update PS1 in Bash (when not using Starship; Zsh uses Starship/PROMPT directly)
if [ -n "${BASH_VERSION:-}" ] && ! command -v starship >/dev/null 2>&1; then
    export PS1='$(aws_prompt_info && echo -n " ")'"$PS1"
fi