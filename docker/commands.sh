# Shared argument/routing registry; handlers retain their explicit lock/barriers.
st_command_contract() {
    local name=$1 registry=$2 command minimum maximum access
    while IFS=$'\t' read -r command minimum maximum access; do
        if [[ "$command" == "$name" ]]; then
            printf '%s\t%s\t%s\n' "$minimum" "$maximum" "$access"
            return 0
        fi
    done < "$registry"
    return 1
}

st_validate_command() {
    local name=$1 count=$2 registry=$3 contract minimum maximum access
    contract=$(st_command_contract "$name" "$registry") || return 1
    IFS=$'\t' read -r minimum maximum access <<< "$contract"
    (( count >= minimum )) || return 1
    [[ "$maximum" == '*' ]] || (( count <= maximum )) || return 1
}
