#!/usr/bin/env bash
set -euo pipefail
repo=${ST_REPO:-$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)}
temporary=$(mktemp -d)
trap 'rm -rf -- "$temporary"' EXIT
javac -encoding UTF-8 -d "$temporary/classes" \
    "$repo/scripts/STArtifactIO.java" "$repo/scripts/STImplementationIdentity.java" \
    "$repo/scripts/STExportText.java" "$repo/scripts/STPipelineRegistry.java" \
    "$repo/tools/java/STToolingContractsTest.java"
java -cp "$temporary/classes" STToolingContractsTest "$repo" "$temporary"
