#!/usr/bin/env bash
set -euo pipefail
repo=${ST_REPO:-$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)}
ghidra_home=${GHIDRA_HOME:-/opt/ghidra}
temporary=$(mktemp -d)
trap 'rm -rf -- "$temporary"' EXIT
test_source="$repo/tools/java/STToolingContractsTest.java"
export_test_source="$repo/tools/java/STExportCopyContractsTest.java"
image_anchor_test_source="$repo/tools/java/STPrivateImageAnchorContractsTest.java"
mapfile -d '' jars < <(find "$ghidra_home" -type f -name '*.jar' -print0 | sort -z)
mapfile -d '' sources < <(find "$repo/scripts" -maxdepth 1 -type f \
    -name 'ST[A-Za-z0-9_]*.java' -print0 | sort -z)
(( ${#jars[@]} != 0 && ${#sources[@]} != 0 )) || {
    echo "Ghidra jars or ST Java sources are missing" >&2
    exit 1
}
classpath=$(IFS=:; echo "${jars[*]}")
javac -encoding UTF-8 -source 21 -target 21 -classpath "$classpath" \
    -d "$temporary/classes" "${sources[@]}" "$test_source" "$export_test_source" "$image_anchor_test_source"
synthetic=$(find "$temporary/classes" -maxdepth 1 -type f \
    -name 'STRecoveryPipeline$[0-9]*.class' -print -quit)
[[ -z "$synthetic" ]] || {
    echo "Recovery pipeline must not depend on a lazy compiler-synthetic nested class: $synthetic" >&2
    exit 1
}
java -cp "$temporary/classes" STToolingContractsTest "$repo" "$temporary"
java -cp "$temporary/classes:$classpath" STExportCopyContractsTest
java -cp "$temporary/classes:$classpath" STPrivateImageAnchorContractsTest
