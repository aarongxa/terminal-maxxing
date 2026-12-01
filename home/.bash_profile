# .bash_profile

# If not running interactively, don't do anything
[ -z "$PS1" ] && return

# TMUX
# aliases and functions
if [ -f ~/.bashrc ]; then
        . ~/.bashrc
fi

# User specific environment and startup programs

PATH=$PATH:$HOME/.local/bin:$HOME/bin

export PATH

alias nt="tmux list-sessions >/dev/null 2>&1 && echo 'Attaching to existing tmux session' && sleep .5 && tmux -2 attach || echo 'Creating new tmux session..' && sleep .5 && sh $HOME/tmux-new-session.sh"
alias t='tmux -2 attach -d'
alias tl='tmux list-sessions'

# mfa () {
# eval $(AWS_PROFILE=$1 bash $HOME/get-aws-creds)
# }

mkcd() {
    mkdir -p "$1" && cd "$1"
}

# KUBECONFIG LOAD
export KUBECONFIG=$(for i in $(find $HOME/.kubes -iname "*.kubeconfig") ; do echo -n ":$i"; done | cut -c 2-)

# Function to run the container
ops-runner() {
    # Set default command to bash if no arguments provided
    local cmd="${@:-bash}"

    # Run docker container with common options
    docker run -it \
        --rm \
        -v "$(pwd)":/workspace \
        --workdir /workspace \
        -v "${HOME}/.ssh":/root/.ssh:ro \
        -v "${HOME}/.aws":/root/.aws:rw \
        -e AWS_PROFILE="${AWS_PROFILE}" \
        -e AWS_REGION="${AWS_REGION}" \
        -e AWS_ACCESS_KEY_ID="${AWS_ACCESS_KEY_ID}" \
        -e AWS_SECRET_ACCESS_KEY="${AWS_SECRET_ACCESS_KEY}" \
        ops-runner \
        bash -c "
            # Set alias
            alias tg=terragrunt

            # Execute the command
            exec $cmd
        "
}


# Personal cheat sheet on SSH login (not in every tmux pane). Quiet: touch ~/.config/myhelp/no-login
if [ -z "$TMUX" ] && [ -t 1 ] && command -v myhelp >/dev/null 2>&1; then
    myhelp --login
fi
