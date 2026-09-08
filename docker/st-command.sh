#!/usr/bin/env bash
set -euo pipefail

repo=${ST_REPO:-/workspace}
project_root=${ST_PROJECT_ROOT:-$repo/proj}
project_name=${ST_PROJECT_NAME:-st}
program=${ST_PROGRAM:-ST.exe}
canonical_root=${ST_CANONICAL_ROOT:-$repo/ghidra}
ghidra_home=${GHIDRA_HOME:-/opt/ghidra}
headless="$ghidra_home/support/analyzeHeadless"
log_root="$repo/.st-local/docker"

export HOME=${HOME:-/home/st}
project_properties="$project_root/$project_name.rep/project.prp"
ghidra_owner=${ST_GHIDRA_OWNER:-}
if [[ -z "$ghidra_owner" && -f "$project_properties" ]]; then
    ghidra_owner=$(sed -n \
        's/.*<STATE NAME="OWNER" TYPE="string" VALUE="\([^"]*\)".*/\1/p' \
        "$project_properties" | head -n 1)
fi
ghidra_owner=${ghidra_owner:-$(id -un)}
if [[ ! "$ghidra_owner" =~ ^[A-Za-z0-9._-]+$ ]]; then
    echo "ST Docker environment rejected: unsupported Ghidra project owner '$ghidra_owner'" >&2
    exit 1
fi
export JAVA_TOOL_OPTIONS="-Duser.home=$HOME -Duser.name=$ghidra_owner -Xmx${ST_JAVA_HEAP:-6g}"
umask 022

fail() {
    echo "ST Docker environment rejected: $*" >&2
    exit 1
}

require_repository() {
    [[ -d "$repo/scripts" ]] || fail "missing $repo/scripts"
    [[ -f "$repo/scripts/STRecoveryLauncher.java" ]] ||
        fail "missing STRecoveryLauncher.java"
    [[ -d "$repo/recovery" ]] || fail "missing $repo/recovery"
    [[ -d "$repo/decomp" ]] || fail "missing $repo/decomp"
    [[ -x "$headless" ]] || fail "missing $headless"
    mkdir -p "$log_root"
}

require_project() {
    require_repository
    [[ -f "$project_root/$project_name.gpr" ]] ||
        fail "missing project $project_root/$project_name.gpr"
    [[ -d "$project_root/$project_name.rep" ]] ||
        fail "missing project database $project_root/$project_name.rep"
    if ! find "$project_root/$project_name.rep" -type f -name '*.gbf' \
            -size +1048576c -print -quit | grep -q .; then
        fail "project database has no materialized large GBF; run git lfs pull"
    fi
    local project_lock
    project_lock=$(find "$project_root" -type f \
        \( -name '*.lock' -o -name '*.lock~' \) -print -quit)
    [[ -z "$project_lock" ]] ||
        fail "Ghidra project is already locked: $project_lock"
}

run_logged() {
    (
    local name=$1
    shift
    mkdir -p "$log_root"
    local latest="$log_root/$name.latest.log"
    local previous="$log_root/$name.previous.log"
    local current="$log_root/.$name.current.log"
    local heartbeat_interval=${ST_HEARTBEAT_INTERVAL_SECONDS:-30}
    [[ "$heartbeat_interval" =~ ^[1-9][0-9]*$ ]] ||
        fail "ST_HEARTBEAT_INTERVAL_SECONDS must be a positive integer"
    [[ ! -f "$latest" ]] || mv -f "$latest" "$previous"
    : > "$current"

    # This background writer is deliberately outside the command-to-tee
    # pipeline: liveness is visible in the terminal without polluting the
    # retained latest/previous diagnostic logs.
    (
        local elapsed=0 hours minutes seconds
        local sleeper=
        trap '[[ -z "$sleeper" ]] || kill "$sleeper" 2>/dev/null || true' EXIT
        trap 'exit 0' TERM INT
        while true; do
            sleep "$heartbeat_interval" &
            sleeper=$!
            wait "$sleeper" || break
            sleeper=
            elapsed=$((elapsed + heartbeat_interval))
            hours=$((elapsed / 3600))
            minutes=$(((elapsed % 3600) / 60))
            seconds=$((elapsed % 60))
            printf 'heartbeat command=%s elapsed=%02d:%02d:%02d process=alive\n' \
                "$name" "$hours" "$minutes" "$seconds"
        done
    ) &
    local heartbeat_pid=$!
    local task_pid=
    trap 'kill "$heartbeat_pid" 2>/dev/null || true; wait "$heartbeat_pid" 2>/dev/null || true' EXIT
    # One owned process group contains the producer and logger. Do not signal
    # the caller's group (which may contain the desktop or another command).
    set -m
    set +e
    # Capture the pipeline status without disabling fail-fast inside a shell
    # function command. Otherwise a failed gate can fall through to later work
    # and a final successful echo can conceal the original failure.
    (
        set +m
        ( set -e; "$@" ) 2>&1 | tee "$current"
        statuses=("${PIPESTATUS[@]}")
        status=${statuses[0]}
        if (( statuses[1] != 0 )); then
            printf 'Log writer failed for %s: exit=%s\n' "$name" "${statuses[1]}" >&2
            (( status != 0 )) || status=${statuses[1]}
        fi
        exit "$status"
    ) &
    task_pid=$!
    set +m
    trap 'kill -TERM -- "-$task_pid" 2>/dev/null || true; wait "$task_pid" 2>/dev/null || true; exit 130' INT
    trap 'kill -TERM -- "-$task_pid" 2>/dev/null || true; wait "$task_pid" 2>/dev/null || true; exit 143' TERM
    wait "$task_pid"
    local status=$?
    set -e
    mv -f "$current" "$latest"
    return "$status"
    )
}

ghidra_save_failed() {
    grep -Eq 'ERROR .* Error during analysis:|REPORT: Save failed for processed file:' "$1"
}

ghidra_script_failed() {
    grep -Eq 'REPORT SCRIPT ERROR:|> Error running script:' "$1"
}

with_project_lock() {
    require_project
    exec 9>"$log_root/project-writer.lock"
    flock -n 9 || fail "another Docker recovery process owns the project writer lock"
    "$@"
}

with_project_read_lock() {
    require_project
    exec 9>"$log_root/project-writer.lock"
    flock -s -n 9 || fail "a Docker recovery writer owns the project lock"
    "$@"
}

project_tree_sha256() {
    (
        cd "$project_root"
        find "$project_name.gpr" "$project_name.rep" -type f -print0 |
            sort -z | xargs -0 sha256sum
    ) | sha256sum | awk '{print $1}'
}

snapshot_field() {
    local metadata=$1
    local field=$2
    awk -F '\t' -v wanted="$field" '$1 == wanted { print $2; found = 1; exit }
        END { if (!found) exit 1 }' "$metadata"
}

validate_sha256() {
    [[ $1 =~ ^[0-9a-f]{64}$ ]] || fail "invalid SHA-256 '$1'"
}

write_snapshot_metadata() {
    local destination=$1
    local semantic=$2
    local packed_sha=$3
    local packed_size=$4
    local normalization=$5
    local packed_file=$6
    local accepted_manifest=${7:-}
    local directory temporary
    directory=$(dirname "$destination")
    temporary="$directory/.$(basename "$destination").tmp"
    {
        printf 'schema_version\t%s\n' 1
        printf 'program\t%s\n' "$program"
        printf 'semantic_sha256\t%s\n' "$semantic"
        printf 'packed_sha256\t%s\n' "$packed_sha"
        printf 'packed_size\t%s\n' "$packed_size"
        printf 'packed_normalization\t%s\n' "$normalization"
        printf 'packed_file\t%s\n' "$packed_file"
        [[ -z "$accepted_manifest" ]] ||
            printf 'accepted_manifest_sha256\t%s\n' "$accepted_manifest"
    } > "$temporary"
    mv -f "$temporary" "$destination"
}

snapshot_program() {
    local snapshot_root="$repo/.st-local/snapshots"
    local metadata="$snapshot_root/$program.snapshot.tsv"
    local previous_metadata="$snapshot_root/$program.snapshot.previous.tsv"
    local temporary_root old_metadata source_before source_after
    mkdir -p "$snapshot_root"
    temporary_root=$(mktemp -d "$repo/.st-local/snapshot-create.XXXXXX")
    old_metadata="$temporary_root/previous-current.tsv"
    [[ ! -f "$metadata" ]] || cp -f "$metadata" "$old_metadata"
    source_before=$(project_tree_sha256)

    local snapshot_options=()
    case ${ST_SNAPSHOT_ALLOW_MISSING_PACKED_TIME:-0} in
        0) ;;
        1) snapshot_options+=(allow-missing-packed-header-time) ;;
        *) fail "ST_SNAPSHOT_ALLOW_MISSING_PACKED_TIME must be 0 or 1" ;;
    esac

    set +e
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" \
        -postScript STEvidenceLedger.java fingerprint "$temporary_root/fingerprint" \
        -postScript STPackedSnapshot.java "$temporary_root/output" \
            "$temporary_root/fingerprint/$program/program_semantic.sha256" \
            "${snapshot_options[@]}"
    local status=$?
    set -e
    source_after=$(project_tree_sha256)
    if [[ "$source_before" != "$source_after" ]]; then
        rm -rf -- "$temporary_root"
        fail "source Ghidra project changed during read-only snapshot: "\
"$source_before -> $source_after"
    fi
    if (( status != 0 )); then
        rm -rf -- "$temporary_root"
        return "$status"
    fi

    local generated_metadata="$temporary_root/output/$program.snapshot.tsv"
    [[ -f "$generated_metadata" ]] || {
        rm -rf -- "$temporary_root"
        fail "snapshot script did not produce metadata"
    }
    local current_file old_file previous_file candidate basename
    current_file=$(snapshot_field "$generated_metadata" packed_file)
    [[ "$current_file" == "$(basename "$current_file")" ]] ||
        fail "snapshot metadata contains a non-local packed_file"
    [[ -f "$temporary_root/output/$current_file" ]] ||
        fail "generated snapshot metadata points at missing $current_file"
    mv -f "$temporary_root/output/$current_file" "$snapshot_root/$current_file"
    mv -f "$generated_metadata" "$metadata"
    old_file=""
    [[ ! -f "$old_metadata" ]] || old_file=$(snapshot_field "$old_metadata" packed_file)
    if [[ -n "$old_file" && "$old_file" != "$current_file" ]]; then
        [[ "$old_file" == "$(basename "$old_file")" ]] ||
            fail "previous snapshot metadata contains a non-local packed_file"
        previous_file=""
        [[ ! -f "$previous_metadata" ]] ||
            previous_file=$(snapshot_field "$previous_metadata" packed_file)
        cp -f "$old_metadata" "$previous_metadata"
        if [[ -n "$previous_file" && "$previous_file" != "$old_file" &&
                "$previous_file" != "$current_file" ]]; then
            rm -f -- "$snapshot_root/$previous_file"
        fi
    fi
    previous_file=""
    [[ ! -f "$previous_metadata" ]] ||
        previous_file=$(snapshot_field "$previous_metadata" packed_file)
    for candidate in "$snapshot_root/$program."*.gzf; do
        [[ -e "$candidate" ]] || continue
        basename=$(basename "$candidate")
        if [[ "$basename" != "$current_file" && "$basename" != "$previous_file" ]]; then
            rm -f -- "$candidate"
        fi
    done
    rm -rf -- "$temporary_root"

    echo "snapshot=$snapshot_root/$current_file"
    echo "semantic_sha256=$(snapshot_field "$metadata" semantic_sha256)"
    echo "packed_sha256=$(snapshot_field "$metadata" packed_sha256)"
    echo "packed_size=$(snapshot_field "$metadata" packed_size)"
    echo "source_project_sha256=$source_after"
}

verify_snapshot() {
    local snapshot_root="$repo/.st-local/snapshots"
    local metadata="$snapshot_root/$program.snapshot.tsv"
    local snapshot expected_semantic expected_packed expected_size
    if (( $# == 0 )); then
        [[ -f "$metadata" ]] || fail "missing snapshot metadata; run snapshot first"
        local packed_file
        packed_file=$(snapshot_field "$metadata" packed_file)
        [[ "$packed_file" == "$(basename "$packed_file")" ]] ||
            fail "snapshot metadata contains a non-local packed_file"
        snapshot="$snapshot_root/$packed_file"
        expected_semantic=$(snapshot_field "$metadata" semantic_sha256)
        expected_packed=$(snapshot_field "$metadata" packed_sha256)
        expected_size=$(snapshot_field "$metadata" packed_size)
    else
        snapshot=$1
        [[ "$snapshot" = /* ]] || snapshot="$repo/$snapshot"
        [[ -f "$snapshot" ]] || fail "missing packed snapshot $snapshot"
        local filename=${snapshot##*/}
        if [[ "$filename" =~ \.([0-9a-f]{64})\.gzf$ ]]; then
            expected_semantic=${BASH_REMATCH[1]}
        else
            fail "explicit snapshot filename must end in .<semantic-sha256>.gzf"
        fi
        expected_packed=$(sha256sum "$snapshot" | awk '{print $1}')
        expected_size=$(stat -c '%s' "$snapshot")
    fi
    validate_sha256 "$expected_semantic"
    validate_sha256 "$expected_packed"
    [[ "$expected_size" =~ ^[0-9]+$ ]] || fail "invalid packed snapshot size"
    [[ -f "$snapshot" ]] || fail "missing packed snapshot $snapshot"

    local actual_packed actual_size source_before source_after temporary_root
    actual_packed=$(sha256sum "$snapshot" | awk '{print $1}')
    actual_size=$(stat -c '%s' "$snapshot")
    [[ "$actual_packed" == "$expected_packed" ]] ||
        fail "packed snapshot SHA-256 mismatch: $expected_packed != $actual_packed"
    [[ "$actual_size" == "$expected_size" ]] ||
        fail "packed snapshot size mismatch: $expected_size != $actual_size"

    source_before=$(project_tree_sha256)
    # ProjectLocator rejects any project path component beginning with '.'.
    # Use the container's disposable /tmp instead of the ignored .st-local tree.
    temporary_root=$(mktemp -d /tmp/st-snapshot-verify.XXXXXX)
    mkdir -p "$temporary_root/project"
    set +e
    "$headless" "$temporary_root/project" verify \
        -import "$snapshot" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" \
        -postScript STEvidenceLedger.java fingerprint "$temporary_root/fingerprint"
    local status=$?
    set -e
    source_after=$(project_tree_sha256)
    if [[ "$source_before" != "$source_after" ]]; then
        rm -rf -- "$temporary_root"
        fail "source Ghidra project changed during snapshot verification: "\
"$source_before -> $source_after"
    fi
    if (( status != 0 )); then
        rm -rf -- "$temporary_root"
        return "$status"
    fi

    local restored_semantic_file="$temporary_root/fingerprint/$program/program_semantic.sha256"
    [[ -f "$restored_semantic_file" ]] || {
        rm -rf -- "$temporary_root"
        fail "restored snapshot did not produce a semantic fingerprint"
    }
    local restored_semantic
    restored_semantic=$(tr -d '[:space:]' < "$restored_semantic_file")
    rm -rf -- "$temporary_root"
    validate_sha256 "$restored_semantic"
    [[ "$restored_semantic" == "$expected_semantic" ]] ||
        fail "restored semantic SHA-256 mismatch: "\
"$expected_semantic != $restored_semantic"

    echo "snapshot_verify=passed"
    echo "snapshot=$snapshot"
    echo "semantic_sha256=$restored_semantic"
    echo "packed_sha256=$actual_packed"
    echo "packed_size=$actual_size"
    echo "source_project_sha256=$source_after"
}

publish_snapshot() {
    # Always refresh from the current local project. A previously verified
    # snapshot may be stale after a later GUI or recovery mutation.
    snapshot_program
    local snapshot_root="$repo/.st-local/snapshots"
    local metadata="$snapshot_root/$program.snapshot.tsv"
    [[ -f "$metadata" ]] || fail "snapshot refresh did not produce metadata"

    # A published checkpoint must round-trip and correspond to the accepted
    # text corpus. Repeat verification so publish cannot bless an unchecked file.
    verify_snapshot

    local packed_file snapshot semantic packed_sha packed_size normalization
    packed_file=$(snapshot_field "$metadata" packed_file)
    [[ "$packed_file" == "$(basename "$packed_file")" ]] ||
        fail "snapshot metadata contains a non-local packed_file"
    snapshot="$snapshot_root/$packed_file"
    semantic=$(snapshot_field "$metadata" semantic_sha256)
    packed_sha=$(snapshot_field "$metadata" packed_sha256)
    packed_size=$(snapshot_field "$metadata" packed_size)
    normalization=$(snapshot_field "$metadata" packed_normalization)
    [[ "$normalization" == "zip-dos-time-1980-01-01+private-metadata-v5" ]] ||
        fail "unsupported packed snapshot normalization '$normalization'"

    local receipt="$repo/recovery/$program/export_receipt.json"
    [[ -f "$receipt" ]] || fail "missing accepted export receipt $receipt"
    local receipt_values receipt_status receipt_semantic receipt_manifest
    receipt_values=$(python3 - "$receipt" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as stream:
    receipt = json.load(stream)
print(receipt.get("status", ""))
print(receipt.get("program_semantic_sha256", ""))
print(receipt.get("current_manifest_sha256", ""))
PY
)
    receipt_status=$(sed -n '1p' <<<"$receipt_values")
    receipt_semantic=$(sed -n '2p' <<<"$receipt_values")
    receipt_manifest=$(sed -n '3p' <<<"$receipt_values")
    [[ "$receipt_status" == "passed" ]] ||
        fail "export receipt is not passed: $receipt_status"
    [[ "$receipt_semantic" == "$semantic" ]] ||
        fail "snapshot semantic SHA-256 does not match accepted export: "\
"$semantic != $receipt_semantic"
    validate_sha256 "$receipt_manifest"

    local canonical_metadata="$canonical_root/$program.snapshot.tsv"
    local canonical_snapshot="$canonical_root/$program.gzf"
    if [[ -f "$canonical_metadata" ]]; then
        local canonical_semantic
        canonical_semantic=""
        canonical_semantic=$(snapshot_field "$canonical_metadata" semantic_sha256 2>/dev/null || true)
        if [[ "$canonical_semantic" == "$semantic" &&
                -f "$canonical_snapshot" ]]; then
            local canonical_packed canonical_size canonical_actual canonical_normalization
            local canonical_manifest
            canonical_packed=$(snapshot_field "$canonical_metadata" packed_sha256)
            canonical_size=$(snapshot_field "$canonical_metadata" packed_size)
            canonical_normalization=$(snapshot_field "$canonical_metadata" packed_normalization)
            canonical_manifest=$(snapshot_field "$canonical_metadata" \
                accepted_manifest_sha256 2>/dev/null || true)
            validate_sha256 "$canonical_packed"
            [[ "$canonical_normalization" == "zip-dos-time-1980-01-01" ||
                    "$canonical_normalization" == "zip-dos-time-1980-01-01+private-metadata-v3" ||
                    "$canonical_normalization" == "zip-dos-time-1980-01-01+private-metadata-v4" ||
                    "$canonical_normalization" == "zip-dos-time-1980-01-01+private-metadata-v5" ]] ||
                fail "unsupported canonical snapshot normalization"
            canonical_actual=$(sha256sum "$canonical_snapshot" | awk '{print $1}')
            [[ "$canonical_actual" == "$canonical_packed" ]] ||
                fail "canonical snapshot SHA-256 mismatch"
            [[ "$(stat -c '%s' "$canonical_snapshot")" == "$canonical_size" ]] ||
                fail "canonical snapshot size mismatch"
            if [[ "$canonical_normalization" == "$normalization" &&
                    "$canonical_packed" == "$packed_sha" &&
                    "$canonical_size" == "$packed_size" ]]; then
                if [[ "$canonical_manifest" != "$receipt_manifest" ]]; then
                    write_snapshot_metadata "$canonical_metadata" "$semantic" \
                        "$canonical_packed" "$canonical_size" \
                        "$canonical_normalization" "$program.gzf" "$receipt_manifest"
                    echo "snapshot_publish=metadata-updated"
                else
                    echo "snapshot_publish=unchanged"
                fi
                echo "semantic_sha256=$semantic"
                echo "canonical_snapshot=$canonical_snapshot"
                return
            fi
        fi
    fi

    mkdir -p "$canonical_root"
    local snapshot_temporary="$canonical_root/.$program.gzf.tmp"
    cp -f "$snapshot" "$snapshot_temporary"
    [[ "$(sha256sum "$snapshot_temporary" | awk '{print $1}')" == "$packed_sha" ]] ||
        fail "canonical snapshot copy failed SHA-256 verification"
    mv -f "$snapshot_temporary" "$canonical_snapshot"
    write_snapshot_metadata "$canonical_metadata" "$semantic" "$packed_sha" \
        "$packed_size" "$normalization" "$program.gzf" "$receipt_manifest"

    echo "snapshot_publish=updated"
    echo "canonical_snapshot=$canonical_snapshot"
    echo "semantic_sha256=$semantic"
    echo "packed_sha256=$packed_sha"
    echo "accepted_manifest_sha256=$receipt_manifest"
}

hydrate_project() {
    require_repository
    local metadata="$canonical_root/$program.snapshot.tsv"
    local packed_file semantic packed_sha packed_size snapshot
    if (( $# == 1 )); then
        snapshot=$1
        [[ "$snapshot" = /* ]] || snapshot="$repo/$snapshot"
        [[ -f "$snapshot" ]] || fail "missing explicit packed snapshot $snapshot"
        local filename=${snapshot##*/}
        semantic=${filename#"$program."}
        semantic=${semantic%.gzf}
        [[ "$filename" == "$program.$semantic.gzf" ]] ||
            fail "explicit snapshot filename must be $program.<semantic-sha256>.gzf"
        validate_sha256 "$semantic"
        packed_sha=$(sha256sum "$snapshot" | awk '{print $1}')
        packed_size=$(stat -c '%s' "$snapshot")
    else
        [[ -f "$metadata" ]] || fail "missing canonical snapshot metadata $metadata"
        packed_file=$(snapshot_field "$metadata" packed_file)
        [[ "$packed_file" == "$(basename "$packed_file")" ]] ||
            fail "canonical metadata contains a non-local packed_file"
        snapshot="$canonical_root/$packed_file"
        semantic=$(snapshot_field "$metadata" semantic_sha256)
        packed_sha=$(snapshot_field "$metadata" packed_sha256)
        packed_size=$(snapshot_field "$metadata" packed_size)
    fi
    validate_sha256 "$semantic"
    validate_sha256 "$packed_sha"
    [[ -f "$snapshot" ]] || fail "missing canonical packed snapshot $snapshot"
    if (( $(stat -c '%s' "$snapshot") < 1024 )) && grep -q \
            '^version https://git-lfs.github.com/spec/v1$' "$snapshot"; then
        fail "canonical snapshot is an LFS pointer; run git lfs pull"
    fi
    [[ "$(sha256sum "$snapshot" | awk '{print $1}')" == "$packed_sha" ]] ||
        fail "canonical packed snapshot SHA-256 mismatch"
    [[ "$(stat -c '%s' "$snapshot")" == "$packed_size" ]] ||
        fail "canonical packed snapshot size mismatch"

    if [[ -e "$project_root/$project_name.gpr" ||
            -e "$project_root/$project_name.rep" ]]; then
        fail "refusing to hydrate over existing local project $project_root/$project_name"
    fi
    mkdir -p "$project_root"
    local staging_name="$project_name-hydrate"
    if [[ -e "$project_root/$staging_name.gpr" ||
            -e "$project_root/$staging_name.rep" ]]; then
        fail "stale hydration staging project exists: $project_root/$staging_name"
    fi
    local temporary_root
    temporary_root=$(mktemp -d /tmp/st-project-hydrate.XXXXXX)
    local import_snapshot="$snapshot"
    if [[ "${snapshot##*/}" != "$program.gzf" ]]; then
        import_snapshot="$temporary_root/$program.gzf"
        cp -f "$snapshot" "$import_snapshot"
        [[ "$(sha256sum "$import_snapshot" | awk '{print $1}')" == "$packed_sha" ]] || {
            rm -rf -- "$temporary_root"
            fail "explicit hydration snapshot copy failed SHA-256 verification"
        }
    fi
    set +e
    "$headless" "$project_root" "$staging_name" \
        -import "$import_snapshot" -noanalysis \
        -scriptPath "$repo/scripts" \
        -postScript STEvidenceLedger.java fingerprint "$temporary_root/fingerprint"
    local status=$?
    set -e
    if (( status != 0 )); then
        rm -rf -- "$temporary_root"
        return "$status"
    fi

    local restored_semantic_file="$temporary_root/fingerprint/$program/program_semantic.sha256"
    [[ -f "$restored_semantic_file" ]] || {
        rm -rf -- "$temporary_root"
        fail "hydrated project did not produce a semantic fingerprint"
    }
    local restored_semantic
    restored_semantic=$(tr -d '[:space:]' < "$restored_semantic_file")
    rm -rf -- "$temporary_root"
    [[ "$restored_semantic" == "$semantic" ]] ||
        fail "hydrated semantic SHA-256 mismatch: $semantic != $restored_semantic"

    [[ -f "$project_root/$staging_name.gpr" &&
        -d "$project_root/$staging_name.rep" ]] ||
        fail "Ghidra did not materialize the hydration staging project"
    mv "$project_root/$staging_name.rep" "$project_root/$project_name.rep"
    mv "$project_root/$staging_name.gpr" "$project_root/$project_name.gpr"

    echo "project_hydrate=passed"
    echo "project=$project_root/$project_name.gpr"
    echo "semantic_sha256=$restored_semantic"
    echo "packed_sha256=$packed_sha"
}

run_recovery() {
    local mode=$1
    local run_mode=$mode
    echo "Submarine Titans decompilation environment"
    echo "repository=$repo"
    echo "project=$project_root/$project_name.gpr"
    echo "program=$program"
    echo "mode=$mode"
    echo "ghidra=$ghidra_home"
    java -version
    local status bootstrap_staging restart_sentinel restart_count diagnostic
    bootstrap_staging="$repo/recovery/$program/pipeline_bootstrap.log.tmp"
    restart_sentinel="$repo/.st-local/restart-after-call-result-cleanup"
    restart_count=0
    while true; do
        rm -f -- "$restart_sentinel"
        diagnostic=$(mktemp "$log_root/recovery-headless-diagnostic.XXXXXX")
        set +e
        "$headless" "$project_root" "$project_name" \
            -process "$program" -noanalysis \
            -scriptPath "$repo/scripts" \
            -postScript STRecoveryLauncher.java "$run_mode" 2>&1 | tee "$diagnostic"
        local -a statuses=("${PIPESTATUS[@]}")
        status=${statuses[0]}
        if (( status == 0 && statuses[1] != 0 )); then status=${statuses[1]}; fi
        set -e
        if ghidra_save_failed "$diagnostic"; then
            status=1
        fi
        if [[ -f "$restart_sentinel" ]]; then
            if (( status != 0 )) && ghidra_save_failed "$diagnostic"; then
                rm -f -- "$restart_sentinel" "$diagnostic"
                return "$status"
            fi
            restart_count=$((restart_count + 1))
            rm -f -- "$restart_sentinel" "$bootstrap_staging" "$diagnostic"
            (( restart_count <= 8 )) ||
                fail "call-result cleanup did not converge after 8 fresh Ghidra processes"
            echo "Restarting Ghidra after committed call-result override cleanup ($restart_count/8)"
            # Cleanup has already committed every earlier phase.  Replaying a
            # full/deep/export ABI pass can cost hours and needlessly perturb
            # the proposal frontier.  Resume only the direct-call-view fixed
            # point in the fresh process.
            run_mode=call-result-refresh
            continue
        fi
        if (( status == 0 )) && ghidra_script_failed "$diagnostic"; then
            status=1
        fi
        rm -f -- "$diagnostic"
        (( status == 0 )) || return "$status"
        [[ ! -f "$bootstrap_staging" ]] ||
            fail "Ghidra reported a script failure; inspect $bootstrap_staging and the retained run logs"
        if [[ "$run_mode" == call-result-refresh &&
                ( "$mode" == export || "$mode" == full-export ) ]]; then
            # ABI state is now fixed and gated.  Export the already-recorded
            # Program without replaying the broad ABI analyzers a third time.
            run_mode=corpus-export
            continue
        fi
        break
    done
}

import_program() {
    require_repository
    local binary="$repo/bin/$program"
    [[ -f "$binary" ]] || fail "missing original binary $binary"
    if [[ -e "$project_root/$project_name.gpr" || \
          -e "$project_root/$project_name.rep" ]]; then
        fail "refusing to import over existing project $project_name"
    fi
    mkdir -p "$project_root"
    "$headless" "$project_root" "$project_name" \
        -import "$binary" -scriptPath "$repo/scripts"
}

generate_source() {
    require_repository
    if python3 "$repo/tools/st_source_reuse.py" \
            --repo "$repo" \
            --corpus "$repo/decomp/ST.exe" \
            --receipt "$repo/recovery/ST.exe/export_receipt.json" \
            --output "$repo/src/ST.exe"; then
        return
    fi
    python3 "$repo/tools/st_source_tree.py" \
        --repo "$repo" \
        --corpus "$repo/decomp/ST.exe" \
        --receipt "$repo/recovery/ST.exe/export_receipt.json" \
        --output "$repo/src/ST.exe"
}

compile_source() {
    require_repository
    local -a baseline_args=()
    if [[ "${1:-}" == "update-baseline" ]]; then
        baseline_args+=(--update-baseline)
    fi
    python3 "$repo/tools/st_compile_audit.py" \
        --source-tree "$repo/src/ST.exe" \
        --output "$repo/.st-local/source-compile-audit-docker/ST.exe" \
        --compiler clang++ \
        --jobs "${ST_COMPILE_JOBS:-4}" \
        --error-limit 64 \
        --baseline "$repo/config/source-compile-regression-baseline.json" \
        "${baseline_args[@]}"
}

audit_q059() {
    require_repository
    python3 "$repo/tools/st_q059_closure.py" \
        --repo "$repo" \
        --corpus "$repo/decomp/ST.exe" \
        --recovery "$repo/recovery/ST.exe" \
        --source-tree "$repo/src/ST.exe" \
        --compile-summary "$repo/.st-local/source-compile-audit-docker/ST.exe/summary.json"
}

audit_q057() {
    require_project
    # Bind every report to the live Program first, then regenerate the two
    # machine evidence frontiers which the closure analyzer validates.  These
    # scripts are read-only even though the common headless launcher opens the
    # project normally.
    run_script STEvidenceLedger.java fingerprint "$repo/recovery"
    run_script STLocalLifetimeAnalyzer.java "$repo/recovery"
    run_script STReturnSemanticsAnalyzer.java "$repo/recovery"
    run_script STValueDomainClosureAnalyzer.java "$repo/recovery"
    python3 "$repo/tools/st_q057_closure.py" \
        --repo "$repo" \
        --corpus "$repo/decomp/ST.exe" \
        --recovery "$repo/recovery/ST.exe" \
        --source-tree "$repo/src/ST.exe" \
        --compile-summary "$repo/.st-local/source-compile-audit-docker/ST.exe/summary.json"
}

link_surface() {
    require_project
    local staging diagnostic status
    staging=$(mktemp -d "$repo/.st-local/link-surface.XXXXXX")
    diagnostic="$staging/headless.log"
    set +e
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" \
        -postScript STLinkSurfaceAnalyzer.java "$staging/machine" \
        >"$diagnostic" 2>&1
    status=$?
    set -e
    if (( status != 0 )) || grep -Eq \
            'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLinkSurfaceAnalyzer' "$diagnostic"; then
        tail -n 80 -- "$diagnostic"
        return 1
    fi
    python3 "$repo/tools/st_object_surface.py" --repo "$repo" \
        --output "$repo/.st-local/link-object-probe" --jobs "${ST_COMPILE_JOBS:-4}"
    python3 "$repo/tools/st_link_surface.py" --repo "$repo" \
        --machine "$staging/machine" --objects "$repo/.st-local/link-object-probe"
}

library_scope() {
    require_project
    local staging diagnostic status family before after
    local families=()
    for family in "$@"; do families+=(--family "$family"); done
    staging=$(mktemp -d "$repo/.st-local/library-scope.XXXXXX")
    diagnostic="$staging/headless.log"
    python3 "$repo/tools/st_library_scope.py" plan --repo "$repo" \
        "${families[@]}" --output "$staging/plan"
    before=$(project_tree_sha256)
    set +e
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" \
        -postScript STLibraryEvidenceAnalyzer.java "$staging/plan" "$staging/machine" \
        >"$diagnostic" 2>&1
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "project files changed during read-only library audit"
    if (( status != 0 )) || grep -Eq \
            'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLibraryEvidenceAnalyzer' "$diagnostic"; then
        tail -n 80 -- "$diagnostic"
        return 1
    fi
    python3 "$repo/tools/st_library_scope.py" audit --repo "$repo" \
        --plan "$staging/plan" --machine "$staging/machine"
}

library_reference() {
    require_project
    local family=$1 scope_dir staging diagnostic status before after
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    python3 "$repo/tools/st_library_reference.py" check --repo "$repo" --scope "$scope_dir"
    staging=$(mktemp -d "$repo/.st-local/library-reference.XXXXXX")
    diagnostic="$staging/headless.log"
    before=$(project_tree_sha256)
    set +e
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly -scriptPath "$repo/scripts" \
        -postScript STLibraryBodyExport.java "$scope_dir" "$staging/raw" \
        >"$diagnostic" 2>&1
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "project changed during read-only reference export"
    if (( status != 0 )) || grep -Eq \
            'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLibraryBodyExport' "$diagnostic"; then
        tail -n 80 -- "$diagnostic"
        return 1
    fi
    python3 "$repo/tools/st_library_reference.py" publish --repo "$repo" --scope "$scope_dir" --raw "$staging/raw"
    python3 "$repo/tools/st_source_tree.py" --repo "$repo" --library-reference "$scope_dir"
    python3 "$repo/tools/st_library_reference.py" compile --repo "$repo" --scope "$scope_dir" --jobs "${ST_COMPILE_JOBS:-4}"
    python3 "$repo/tools/st_library_reference.py" verify-debt --repo "$repo" --scope "$scope_dir"
}

library_views() {
    local family=$1 scope_dir
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    python3 "$repo/tools/st_library_views.py" analyze --repo "$repo" --scope "$scope_dir" || return
    python3 "$repo/tools/st_source_tree.py" --repo "$repo" --library-reference "$scope_dir" --library-views --library-declaration-probe || return
    python3 "$repo/tools/st_source_tree.py" --repo "$repo" --library-reference "$scope_dir" --library-views || return
    python3 "$repo/tools/st_library_reference.py" compile --repo "$repo" --scope "$scope_dir" --jobs "${ST_COMPILE_JOBS:-4}" || return
    python3 "$repo/tools/st_library_reference.py" verify-debt --repo "$repo" --scope "$scope_dir" || return
}

library_breakpoints() {
    local family=$1 scope_dir staging diagnostic status before after
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    python3 "$repo/tools/st_library_reference.py" verify --repo "$repo" --scope "$scope_dir"
    staging=$(mktemp -d "$repo/.st-local/library-breakpoints.XXXXXX")
    diagnostic="$staging/headless.log"
    before=$(project_tree_sha256)
    set +e
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly -scriptPath "$repo/scripts" \
        -postScript STLibraryBreakpointExport.java "$scope_dir" "$staging/raw" \
        >"$diagnostic" 2>&1
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "project changed during read-only breakpoint projection"
    if (( status != 0 )) || grep -Eq \
            'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLibraryBreakpointExport' "$diagnostic"; then
        tail -n 80 -- "$diagnostic"
        return 1
    fi
    python3 "$repo/tools/st_library_breakpoints.py" publish --repo "$repo" --scope "$scope_dir" --raw "$staging/raw"
    python3 "$repo/tools/st_source_tree.py" --repo "$repo" --library-reference "$scope_dir" --library-breakpoints
    python3 "$repo/tools/st_library_breakpoints.py" compile --repo "$repo" --scope "$scope_dir" --jobs "${ST_COMPILE_JOBS:-4}"
    python3 "$repo/tools/st_library_breakpoints.py" verify-debt --repo "$repo" --scope "$scope_dir"
}

library_output_effects() {
    local family=$1 scope_dir
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    python3 "$repo/tools/st_library_output_effects.py" publish --repo "$repo" --scope "$scope_dir"
    python3 "$repo/tools/st_library_output_effects.py" verify --repo "$repo" --scope "$scope_dir"
}

library_virtual_tails() {
    local family=$1 scope_dir staging diagnostic status before after
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    staging=$(mktemp -d "$repo/.st-local/library-virtual-tails.XXXXXX") || return
    diagnostic="$staging/headless.log"
    python3 "$repo/tools/st_library_virtual_tails.py" plan --repo "$repo" --scope "$scope_dir" --plan "$staging/plan" || return
    before=$(project_tree_sha256) || return
    set +e
    "$headless" "$project_root" "$project_name" -process "$program" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" \
        -postScript STLibraryEvidenceAnalyzer.java "$staging/plan" "$staging/machine" \
        -postScript STLibraryTableCells.java "$staging/plan" "$staging/machine" \
        -postScript STLibraryContinuationAudit.java "$staging/plan" "$staging/machine/continuations" \
        >"$diagnostic" 2>&1
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "project changed during virtual-tail inspection"
    if (( status != 0 )) || grep -Eq 'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLibrary(TableCells|EvidenceAnalyzer|ContinuationAudit)' "$diagnostic"; then
        tail -n 80 -- "$diagnostic"
        return 1
    fi
    python3 "$repo/tools/st_library_virtual_tails.py" publish --repo "$repo" --scope "$scope_dir" --plan "$staging/plan" --machine "$staging/machine" || return
    python3 "$repo/tools/st_library_virtual_tails.py" verify --repo "$repo" --scope "$scope_dir"
}

library_return_trial() {
    local family=$1 mode=${2:-return} neutral_control=${3:-} rejected=${4:-} scope_dir staging diagnostic status before after driver script
    local -a plan_args=()
    case "$mode" in
        return) driver=st_library_return_trial.py; script=STLibraryReturnTrial.java ;;
        parameter)
            driver=st_library_parameter_trial.py; script=STLibraryParameterTrial.java
            plan_args=(--domain "${neutral_control:-all}")
            ;;
        parameter-source|private-parameter|private-source|private-prefix|private-prefix-source)
            if [[ "$mode" == parameter-source ]]; then
                driver=st_library_parameter_source_trial.py; script=STLibraryParameterSourceTrial.java
            elif [[ "$mode" == private-source ]]; then
                driver=st_library_private_source_trial.py; script=STLibraryPrivateSourceTrial.java
            elif [[ "$mode" == private-prefix-source ]]; then
                driver=st_library_private_prefix_trial.py; script=STLibraryPrivatePrefixSourceTrial.java
            elif [[ "$mode" == private-prefix ]]; then
                driver=st_library_private_prefix_trial.py; script=STLibraryPrivatePrefixTrial.java
            else
                driver=st_library_private_parameter_trial.py; script=STLibraryPrivateParameterTrial.java
            fi
            [[ -n "$neutral_control" ]] || fail "private trial requires the sealed opaque control"
            [[ "$neutral_control" = /* ]] || neutral_control="$repo/$neutral_control"
            plan_args=(--neutral-control "$neutral_control")
            if [[ "$mode" == private-prefix || "$mode" == private-prefix-source ]]; then
                [[ -n "$rejected" ]] || fail "prefix probe requires the sealed failed full-source control"
                [[ "$rejected" = /* ]] || rejected="$repo/$rejected"
                plan_args+=(--rejected "$rejected")
                [[ "$mode" != private-prefix-source ]] || plan_args+=(--full-source)
            fi
            ;;
        *) fail "unsupported library ABI trial mode" ;;
    esac
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    staging=$(mktemp -d "$repo/.st-local/library-$mode-trial.XXXXXX") || return
    diagnostic="$staging/headless.log"
    python3 "$repo/tools/$driver" plan --repo "$repo" --scope "$scope_dir" --plan "$staging/plan" "${plan_args[@]}" || return
    before=$(project_tree_sha256) || return
    set +e
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly -scriptPath "$repo/scripts" \
        -postScript "$script" "$staging/plan" "$staging/trial" \
        >"$diagnostic" 2>&1
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "project changed during rollback-only $mode trial"
    if (( status != 0 )) || grep -Eq \
            'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLibrary(Return|Parameter|ParameterSource|PrivateParameter|PrivateSource|PrivatePrefix|PrivatePrefixSource)Trial' "$diagnostic"; then
        tail -n 80 -- "$diagnostic"
        return 1
    fi
    python3 "$repo/tools/$driver" verify --repo "$repo" --scope "$scope_dir" --plan "$staging/plan" --trial "$staging/trial" || return
    if [[ "$mode" == return ]]; then
        python3 "$repo/tools/st_library_trial_compile.py" --repo "$repo" --scope "$scope_dir" --plan "$staging/plan" --trial "$staging/trial" --jobs "${ST_COMPILE_JOBS:-4}" || return
    elif [[ "$mode" == parameter-source ]]; then
        python3 "$repo/tools/st_library_parameter_compile.py" --repo "$repo" --scope "$scope_dir" --stage "$staging" || return
    fi
    echo "$mode trial staged at $staging; no persistent application"
    if [[ "$mode" == parameter-source ]]; then
        echo "Complete game/library compiler controls passed; provider/ABI acceptance and persistence remain separate"
    elif [[ "$mode" != return ]]; then
        echo "Parameter trial is NOT compiler/provider/ABI acceptance; full affected game/library source controls are still required"
    fi
}

library_trial_frontier() {
    local family=$1 rejected=$2 scope_dir staging diagnostic before after status
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    [[ "$rejected" = /* ]] || rejected="$repo/$rejected"
    staging=$(mktemp -d "$repo/.st-local/library-trial-frontier.XXXXXX") || return
    diagnostic="$staging/headless.log"
    python3 "$repo/tools/st_library_trial_frontier.py" plan --repo "$repo" --scope "$scope_dir" \
        --rejected "$rejected" --plan "$staging/plan" || return
    before=$(project_tree_sha256) || return
    set +e
    "$headless" "$project_root" "$project_name" -process "$program" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" -postScript STLibraryEvidenceAnalyzer.java "$staging/plan" "$staging/machine" \
        >"$diagnostic" 2>&1
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "project changed during read-only trial-frontier inspection"
    if (( status != 0 )) || grep -Eq 'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLibraryEvidenceAnalyzer' "$diagnostic"; then
        tail -n 60 -- "$diagnostic"
        return 1
    fi
    python3 "$repo/tools/st_library_trial_frontier.py" verify --repo "$repo" --scope "$scope_dir" \
        --rejected "$rejected" --plan "$staging/plan" --machine "$staging/machine" || return
    echo "Read-only trial frontier staged at $staging; original library selection and Program unchanged"
}

library_return_apply_trial() {
    local family=$1 prior=$2 scope_dir staging clone_root before after status
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    [[ "$prior" = /* ]] || prior="$repo/$prior"
    prior=$(realpath "$prior") || return
    [[ "$prior" == "$repo/.st-local/"* ]] || fail "passed trial must be in ignored repository staging"
    python3 "$repo/tools/st_library_trial_compile.py" --repo "$repo" --scope "$scope_dir" \
        --plan "$prior/plan" --trial "$prior/trial" --promote || return
    staging=$(mktemp -d "$repo/.st-local/library-return-apply-trial.XXXXXX") || return
    # Ghidra project locators reject path components beginning with a dot.
    # Reports remain in .st-local; the fresh project lives under ignored proj/.
    clone_root="$repo/proj/return-trials/${staging##*/}"
    before=$(project_tree_sha256) || return
    set +e
    (
        # Exercise the real commit/save branch only in a fresh reimport of the
        # verified packed checkpoint. Never point this test at the live project.
        project_root="$clone_root"
        project_name=candidate
        set -e
        hydrate_project >"$staging/hydrate.log" 2>&1 || exit
        run_script STLibraryReturnApplier.java "$prior/plan" "$staging/applied" "$prior/trial" \
            >"$staging/apply.log" 2>&1 || exit
        "$headless" "$project_root" "$project_name" -process "$program" -noanalysis -readOnly \
            -scriptPath "$repo/scripts" \
            -postScript STEvidenceLedger.java fingerprint "$staging/reopened" \
            >"$staging/reopen.log" 2>&1
    )
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "authoritative project changed during clone application test"
    if (( status != 0 )) || grep -Eq 'REPORT SCRIPT ERROR:|> Error running script:' "$staging/"*.log; then
        tail -n 60 -- "$staging/"*.log
        return 1
    fi
    python3 "$repo/tools/st_library_return_trial.py" verify-applied --repo "$repo" --scope "$scope_dir" \
        --plan "$prior/plan" --trial "$prior/trial" --applied "$staging/applied" --reopened "$staging/reopened" || return
    echo "Persistent application tested in $clone_root only; reports=$staging; accepted project and snapshot unchanged"
}

library_parameter_apply_trial() {
    local family=$1 prior=$2 scope_dir staging clone_root before after status
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    [[ "$prior" = /* ]] || prior="$repo/$prior"
    prior=$(realpath "$prior") || return
    [[ "$prior" == "$repo/.st-local/"* ]] || fail "passed control must be in ignored repository staging"
    staging=$(mktemp -d "$repo/.st-local/library-parameter-apply-trial.XXXXXX") || return
    clone_root="$repo/proj/parameter-trials/${staging##*/}"
    python3 "$repo/tools/st_library_parameter_promotion.py" promote --repo "$repo" --scope "$scope_dir" \
        --stage "$prior" --clone-root "$clone_root" --promotion "$staging/promotion" || return
    before=$(project_tree_sha256) || return
    set +e
    (
        project_root="$clone_root"
        project_name=candidate
        set -e
        hydrate_project >"$staging/hydrate.log" 2>&1 || exit
        run_script STLibraryParameterApplier.java "$staging/promotion" "$staging/applied" \
            >"$staging/apply.log" 2>&1 || exit
        "$headless" "$project_root" "$project_name" -process "$program" -noanalysis -readOnly \
            -scriptPath "$repo/scripts" -postScript STEvidenceLedger.java fingerprint "$staging/reopened" \
            >"$staging/reopen.log" 2>&1
    )
    status=$?
    set -e
    after=$(project_tree_sha256)
    [[ "$before" == "$after" ]] || fail "authoritative project changed during parameter clone test"
    if (( status != 0 )) || grep -Eq 'REPORT SCRIPT ERROR:|> Error running script:' "$staging/"*.log; then
        tail -n 60 -- "$staging/"*.log
        return 1
    fi
    python3 "$repo/tools/st_library_parameter_promotion.py" verify-applied --repo "$repo" --scope "$scope_dir" \
        --promotion "$staging/promotion" --applied "$staging/applied" --reopened "$staging/reopened" || return
    echo "Exact parameter candidate saved and reopened in $clone_root only; reports=$staging"
}

library_parameter_live() {
    local family=$1 archive=$2 scope_dir staging status
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    [[ "$archive" = /* ]] || archive="$repo/$archive"
    archive=$(realpath "$archive") || return
    [[ "$archive" == "$repo/.st-local/"* && -f "$archive" ]] || fail "history must be a retained local archive"
    staging=$(mktemp -d "$repo/.st-local/library-parameter-live.XXXXXX") || return
    python3 "$repo/tools/st_library_parameter_live.py" prepare --repo "$repo" --scope "$scope_dir" \
        --archive "$archive" --project-root "$project_root" --project-name "$project_name" \
        --promotion "$staging/promotion" >"$staging/prepare.log" 2>&1 || {
            tail -n 50 "$staging/prepare.log"; return 1;
        }
    run_script STLibraryParameterLiveApplier.java "$staging/promotion" "$staging/applied" \
        >"$staging/apply.log" 2>&1 || { tail -n 70 "$staging/apply.log"; return 1; }
    set +e
    "$headless" "$project_root" "$project_name" -process "$program" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" -postScript STEvidenceLedger.java fingerprint "$staging/reopened" \
        >"$staging/reopen.log" 2>&1
    status=$?
    set -e
    if (( status != 0 )) || ghidra_script_failed "$staging/reopen.log"; then
        tail -n 60 "$staging/reopen.log"; return 1
    fi
    python3 "$repo/tools/st_library_parameter_live.py" verify-applied --repo "$repo" \
        --promotion "$staging/promotion" --applied "$staging/applied" --reopened "$staging/reopened" || return
    echo "Exact live parameter candidate saved/reopened; not yet published; reports=$staging"
}

library_parameter_accept() {
    local family=$1 prior=$2 compiled=$3 previous=$4 scope_dir staging path
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    [[ "$prior" = /* ]] || prior="$repo/$prior"
    [[ "$compiled" = /* ]] || compiled="$repo/$compiled"
    [[ "$previous" = /* ]] || previous="$repo/$previous"
    for path in "$prior" "$compiled" "$previous"; do
        [[ "$(realpath "$path")" == "$repo/.st-local/"* ]] || fail "application/compiler controls must remain local"
    done
    staging=$(mktemp -d "$repo/.st-local/library-parameter-epoch.XXXXXX") || return
    python3 "$repo/tools/st_library_parameter_epoch.py" --repo "$repo" --scope "$scope_dir" \
        --promotion "$prior/promotion" --applied "$prior/applied" --reopened "$prior/reopened" \
        --game-compile "$compiled" --prior-game-compile "$previous" --replay "$staging/history" || return
    echo "Exact declaration successor accepted; inherited library debt/provider obligations remain; reports=$staging"
}

library_boundary() {
    local family=$1 scope_dir staging diagnostic status before after iteration current next settled=0
    [[ "$family" =~ ^LIBRARY_[A-Z0-9]+(_[A-Z0-9]+)*$ ]] || fail "expected one exact LIBRARY_* tag"
    family=${family#LIBRARY_}
    scope_dir="$repo/recovery/ST.exe/libraries/${family/_//}"
    staging=$(mktemp -d "$repo/.st-local/library-boundary.XXXXXX")
    current="$staging/pass-0"
    python3 "$repo/tools/st_library_boundary.py" plan --repo "$repo" --scope "$scope_dir" --plan "$current/plan" || return
    before=$(project_tree_sha256)
    for ((iteration=0; iteration<8; iteration++)); do
        diagnostic="$current/headless.log"
        set +e
        "$headless" "$project_root" "$project_name" \
            -process "$program" -noanalysis -readOnly -scriptPath "$repo/scripts" \
            -postScript STLibraryEvidenceAnalyzer.java "$current/plan" "$current/machine" \
            >"$diagnostic" 2>&1
        status=$?
        set -e
        after=$(project_tree_sha256)
        [[ "$before" == "$after" ]] || fail "project changed during read-only boundary audit"
        if (( status != 0 )) || grep -Eq \
                'REPORT SCRIPT ERROR:|> Error running script:|ERROR.*STLibraryEvidenceAnalyzer' "$diagnostic"; then
            tail -n 80 -- "$diagnostic"
            return 1
        fi
        next="$staging/pass-$((iteration+1))"
        if python3 "$repo/tools/st_library_boundary.py" extend --repo "$repo" --scope "$scope_dir" \
                --plan "$current/plan" --machine "$current/machine" --output "$next/plan"; then
            settled=1
            break
        else
            status=$?
            (( status == 3 )) || return "$status"
        fi
        current="$next"
    done
    (( settled == 1 )) || fail "boundary inspection did not reach a fixed point in eight read-only passes"
    python3 "$repo/tools/st_library_boundary.py" publish --repo "$repo" --scope "$scope_dir" --plan "$current/plan" --machine "$current/machine"
    python3 "$repo/tools/st_library_boundary.py" verify --repo "$repo" --scope "$scope_dir"
}

doctor() {
    require_project
    echo "repository=$repo"
    echo "project=$project_root/$project_name.gpr"
    echo "program=$program"
    grep -E '^(application\.name|application\.version|application\.release\.name)=' \
        "$ghidra_home/Ghidra/application.properties" || true
    java -version
    javac -version
    clang++ --version | sed -n '1p'
    python3 --version
    git lfs version
    echo "scripts=$(find "$repo/scripts" -maxdepth 1 -type f -name 'ST*.java' | wc -l)"
    echo "doctor=passed"
}

script_load_audit() {
    require_project
    local output
    output=$(mktemp -d "$repo/.st-local/script-load.XXXXXX")
    "$headless" "$project_root" "$project_name" \
        -process "$program" -readOnly -noanalysis \
        -scriptPath "$repo/scripts" -postScript STScriptLoadAudit.java "$output"
    [[ -s "$output/script_load_audit.tsv" ]] || fail "script loading audit did not complete"
    printf 'Script loading audit: %s\n' "$output/script_load_audit.tsv"
}

tooling_proof_audit() {
    require_project
    local sources=$1 script=$2 output
    [[ "$sources" == "$repo/"* && -d "$sources" ]] || fail "expected repository-local source directory"
    [[ "$script" =~ ^ST[A-Za-z0-9_]+Analyzer\.java$ ]] || fail "expected analyzer basename"
    output=$(mktemp -d "$repo/.st-local/tooling-proof.XXXXXX")
    "$headless" "$project_root" "$project_name" -process "$program" -readOnly -noanalysis \
        -scriptPath "$sources;$repo/scripts" -postScript STToolingProofAudit.java "$sources" "$script" "$output"
    [[ -s "$output/tooling-proof-passed.txt" ]] || fail "read-only proof audit did not complete"
    printf 'Proof replay: %s\n' "$output"
}

headless_smoke() {
    require_project
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly
}

indirect_callsite_audit() {
    require_project
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis -readOnly \
        -scriptPath "$repo/scripts" \
        -postScript STIndirectCallsiteAnalyzer.java "$repo/recovery"
}

run_script() {
    require_project
    local script=${1:-}
    shift || true
    [[ "$script" =~ ^ST[A-Za-z0-9_]+\.java$ ]] ||
        fail "run-script requires one repository ST*.java basename"
    [[ -f "$repo/scripts/$script" ]] || fail "missing script $repo/scripts/$script"
    local diagnostic status
    diagnostic=$(mktemp "$log_root/run-script-diagnostic.XXXXXX")
    set +e
    "$headless" "$project_root" "$project_name" \
        -process "$program" -noanalysis \
        -scriptPath "$repo/scripts" \
        -postScript "$script" "$@" 2>&1 | tee "$diagnostic"
    local -a statuses=("${PIPESTATUS[@]}")
    status=${statuses[0]}
    if (( status == 0 && statuses[1] != 0 )); then status=${statuses[1]}; fi
    set -e
    if (( status == 0 )) &&
            { ghidra_script_failed "$diagnostic" || ghidra_save_failed "$diagnostic"; }; then
        status=1
    fi
    rm -f -- "$diagnostic"
    return "$status"
}

command=${1:-full-export}
shift || true
source "$repo/docker/commands.sh"
st_validate_command "$command" "$#" "$repo/docker/commands.tsv" ||
    fail "unknown command or invalid arguments: $command (see docker/commands.tsv)"

case "$command" in
    windows-toolchain-check)
        (( $# <= 1 )) && [[ ${1:-} == "" || ${1:-} == --coff-only ]] ||
            fail "windows-toolchain-check accepts only optional --coff-only"
        run_logged windows-toolchain-check python3 "$repo/tools/st_windows_x86_probe.py" --repo "$repo" "$@"
        ;;
    tooling-proof-audit)
        (( $# == 2 )) || fail "tooling-proof-audit requires a source directory and analyzer basename"
        with_project_read_lock run_logged tooling-proof-audit tooling_proof_audit "$@"
        ;;
    tooling-check)
        (( $# == 0 )) || fail "tooling-check accepts no arguments"
        run_logged tooling-check python3 "$repo/tools/st_tooling.py" check
        run_logged tooling-java-contracts bash "$repo/docker/test-java-contracts.sh"
        ;;
    core|deep|abi-refresh|callable-refresh|call-result-refresh|corpus-export|full|export|full-export)
        (( $# == 0 )) || fail "$command accepts no additional arguments"
        with_project_lock run_logged "recovery-$command" run_recovery "$command"
        ;;
    build-scripts)
        (( $# == 0 )) || fail "build-scripts accepts no additional arguments"
        require_repository
        run_logged script-build bash "$repo/docker/build-scripts.sh"
        ;;
    source-tree)
        (( $# == 0 )) || fail "source-tree accepts no additional arguments"
        run_logged source-tree generate_source
        ;;
    compile-audit)
        (( $# == 0 )) || fail "compile-audit accepts no additional arguments"
        run_logged compile-audit compile_source
        ;;
    compile-audit-baseline)
        (( $# == 0 )) || fail "compile-audit-baseline accepts no additional arguments"
        run_logged compile-audit compile_source update-baseline
        ;;
    source-audit)
        (( $# == 0 )) || fail "source-audit accepts no additional arguments"
        run_logged source-tree generate_source
        run_logged compile-audit compile_source
        ;;
    q057-audit)
        (( $# == 0 )) || fail "q057-audit accepts no additional arguments"
        with_project_lock run_logged q057-audit audit_q057
        ;;
    q059-audit)
        (( $# == 0 )) || fail "q059-audit accepts no additional arguments"
        run_logged q059-audit audit_q059
        ;;
    link-surface)
        (( $# == 0 )) || fail "link-surface accepts no additional arguments"
        with_project_read_lock run_logged link-surface link_surface
        ;;
    library-scope)
        (( $# > 0 )) || fail "library-scope requires one or more exact LIBRARY_* tags"
        with_project_read_lock run_logged library-scope library_scope "$@"
        ;;
    library-reference)
        (( $# == 1 )) || fail "library-reference requires one audited LIBRARY_* tag"
        with_project_read_lock run_logged library-reference library_reference "$1"
        ;;
    library-views)
        (( $# == 1 )) || fail "library-views requires one audited LIBRARY_* tag"
        run_logged library-views library_views "$1"
        ;;
    library-breakpoints)
        (( $# == 1 )) || fail "library-breakpoints requires one audited LIBRARY_* tag"
        with_project_read_lock run_logged library-breakpoints library_breakpoints "$1"
        ;;
    library-boundary)
        (( $# == 1 )) || fail "library-boundary requires one audited LIBRARY_* tag"
        with_project_read_lock run_logged library-boundary library_boundary "$1"
        ;;
    library-output-effects)
        (( $# == 1 )) || fail "library-output-effects requires one audited LIBRARY_* tag"
        with_project_read_lock run_logged library-output-effects library_output_effects "$1"
        ;;
    library-virtual-tails)
        (( $# == 1 )) || fail "library-virtual-tails requires one audited LIBRARY_* tag"
        with_project_read_lock run_logged library-virtual-tails library_virtual_tails "$1"
        ;;
    library-return-trial)
        (( $# == 1 )) || fail "library-return-trial requires one audited LIBRARY_* tag"
        with_project_read_lock run_logged library-return-trial library_return_trial "$1"
        ;;
    library-parameter-trial)
        (( $# >= 1 && $# <= 2 )) || fail "library-parameter-trial requires an audited LIBRARY_* tag and optional all/pointer-cells domain"
        [[ "${2:-all}" == all || "${2:-all}" == pointer-cells ]] || fail "unknown parameter domain"
        with_project_read_lock run_logged library-parameter-trial library_return_trial "$1" parameter "${2:-all}"
        ;;
    library-private-parameter-trial)
        (( $# == 2 )) || fail "library-private-parameter-trial requires an audited tag and a sealed opaque control"
        with_project_read_lock run_logged library-private-parameter-trial library_return_trial "$1" private-parameter "$2"
        ;;
    library-parameter-source-trial)
        (( $# == 2 )) || fail "library-parameter-source-trial requires an audited tag and a passing parameter control"
        with_project_read_lock run_logged library-parameter-source-trial library_return_trial "$1" parameter-source "$2"
        ;;
    library-private-source-trial)
        (( $# == 2 )) || fail "library-private-source-trial requires an audited tag and a sealed opaque control"
        with_project_read_lock run_logged library-private-source-trial library_return_trial "$1" private-source "$2"
        ;;
    library-private-prefix-trial)
        (( $# == 3 )) || fail "library-private-prefix-trial requires an audited tag, a sealed opaque control and a sealed failed full-source control"
        with_project_read_lock run_logged library-private-prefix-trial library_return_trial "$1" private-prefix "$2" "$3"
        ;;
    library-private-prefix-source-trial)
        (( $# == 3 )) || fail "library-private-prefix-source-trial requires an audited tag and both sealed controls"
        with_project_read_lock run_logged library-private-prefix-source-trial library_return_trial "$1" private-prefix-source "$2" "$3"
        ;;
    library-trial-frontier)
        (( $# == 2 )) || fail "library-trial-frontier requires an audited tag and a rejected full-source trial"
        with_project_read_lock run_logged library-trial-frontier library_trial_frontier "$1" "$2"
        ;;
    library-return-apply-trial)
        (( $# == 2 )) || fail "library-return-apply-trial requires one LIBRARY_* tag and a passed trial staging directory"
        with_project_read_lock run_logged library-return-apply-trial library_return_apply_trial "$1" "$2"
        ;;
    library-parameter-apply-trial)
        (( $# == 2 )) || fail "library-parameter-apply-trial requires an exact library tag and completed source control"
        with_project_read_lock run_logged library-parameter-apply-trial library_parameter_apply_trial "$1" "$2"
        ;;
    library-parameter-apply)
        (( $# == 2 )) || fail "library-parameter-apply requires an exact library tag and replayable saved-clone history"
        with_project_lock run_logged library-parameter-apply library_parameter_live "$1" "$2"
        ;;
    library-parameter-accept)
        (( $# == 4 )) || fail "library-parameter-accept requires tag, live result, new game compile and prior game compile"
        with_project_read_lock run_logged library-parameter-accept library_parameter_accept "$1" "$2" "$3" "$4"
        ;;
    import)
        (( $# == 0 )) || fail "import accepts no additional arguments"
        require_repository
        exec 9>"$log_root/project-writer.lock"
        flock -n 9 || fail "another Docker process owns the project writer lock"
        run_logged import import_program
        ;;
    doctor|version)
        (( $# == 0 )) || fail "$command accepts no additional arguments"
        run_logged doctor doctor
        ;;
    headless-smoke)
        (( $# == 0 )) || fail "headless-smoke accepts no additional arguments"
        with_project_read_lock run_logged headless-smoke headless_smoke
        ;;
    script-load-audit)
        (( $# == 0 )) || fail "$command accepts no additional arguments"
        with_project_read_lock run_logged script-load-audit script_load_audit
        ;;
    indirect-callsite-audit)
        (( $# == 0 )) || fail "indirect-callsite-audit accepts no additional arguments"
        with_project_read_lock run_logged indirect-callsite-audit indirect_callsite_audit
        ;;
    run-script)
        (( $# >= 1 )) || fail "run-script requires STScript.java and optional arguments"
        script_name=${1%.java}
        with_project_lock run_logged "script-$script_name" run_script "$@"
        ;;
    snapshot)
        (( $# == 0 )) || fail "snapshot accepts no additional arguments"
        with_project_read_lock run_logged snapshot snapshot_program
        ;;
    snapshot-verify)
        (( $# <= 1 )) || fail "snapshot-verify accepts at most one snapshot path"
        with_project_read_lock run_logged snapshot-verify verify_snapshot "$@"
        ;;
    snapshot-publish)
        (( $# == 0 )) || fail "snapshot-publish accepts no additional arguments"
        with_project_read_lock run_logged snapshot-publish publish_snapshot
        ;;
    project-hydrate)
        (( $# <= 1 )) || fail "project-hydrate accepts at most one snapshot path"
        require_repository
        exec 9>"$log_root/project-writer.lock"
        flock -n 9 || fail "another Docker process owns the project writer lock"
        run_logged project-hydrate hydrate_project "$@"
        ;;
    shell)
        exec /bin/bash "$@"
        ;;
    *)
        fail "unknown command '$command'; expected core, deep, abi-refresh, callable-refresh, "\
"call-result-refresh, corpus-export, full, export, full-export, build-scripts, run-script, "\
"source-tree, compile-audit, compile-audit-baseline, source-audit, q057-audit, q059-audit, link-surface, library-scope, library-reference, library-views, library-breakpoints, library-boundary, library-output-effects, library-virtual-tails, library-parameter-trial, library-parameter-apply-trial, library-return-trial, library-return-apply-trial, windows-toolchain-check, import, doctor, "\
"headless-smoke, indirect-callsite-audit, snapshot, snapshot-verify, snapshot-publish, "\
"project-hydrate, or shell"
        ;;
esac
