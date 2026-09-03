# Tooling maintenance

This is the engineering entry point. Recovery evidence rules remain in
[AGENTS.md](../AGENTS.md); accepted results and the next semantic task remain
in [the recovery queue](recovery-task-queue.md). Q-057–Q-059 are not reopened by
a tooling change. The detailed engineering backlog is
[tooling-refactor-roadmap.md](tooling-refactor-roadmap.md).

## Boundaries

| Area | Stable entry | Implementation / contract |
| --- | --- | --- |
| Source assembly | `tools/st_source_tree.py` | `sttool/source/`: lexical helpers, type emission, boundaries, calls, storage, readability, publication; one writer, no new semantic evidence |
| Artifact IO | existing library CLIs | `sttool/artifacts.py`: quoted TSV and explicit legacy escape dialect; UTF-8, exact ordering and independent returned rows |
| Verification | existing `verify` commands | `sttool/snapshot.py`: command-local content cache, completed proof reuse, final content revalidation; never persistent trust |
| Producer identity | existing manifest fields | `sttool/producers.py`, `STImplementationIdentity`: sorted transitive local source closure; no paths outside the repo, timestamps or mtime identity |
| Java loading | `STRecoveryPipeline` / `script-load-audit` | `STScriptLoading`: actual Ghidra provider, helpers loaded, runnable scripts instantiated, exact source resolution |
| Java facts | `STPrototypeAnalyzer` | `STMachineFacts`, `STMachineIndex`: neutral Listing facts in one unchanged Program epoch; no native High cache |
| Text projection | `STDecompExport` | `STExportText`: pure spelling passes; original invocation order and semantic fingerprints remain in the exporter |
| Scheduling | existing pipeline modes | `STPipelineRegistry`: cache inputs/outputs and explicit previous-epoch feedback; procedural fixed points and ABI/transaction barriers are unchanged |
| Process execution | `docker/run.sh` | `docker/commands.tsv`: routing/arguments/project access; handlers keep their explicit locks; complete producer/logger exit status and owned-child cleanup |

Source mixins are mechanical responsibility boundaries, not independent writers
or plug-in policy engines. `SourceTreeGenerator` still owns one generation
context. A later context/interface extraction must preserve exact pass order
and the same byte-equivalence gates. Do not extend the mixins with new hidden
cross-domain state merely because methods can access `self`.

## Producer identity and compatible bindings

A facade's implementation identity is the sorted transitive closure of its
repository-local Python imports or Java helper dependencies. Editing a helper
therefore invalidates every artifact whose producer actually depends on it.
This identity is separate from semantic Program and function fingerprints.

Some cross-language manifests predate transitive identities and their Java
consumers compare a path-keyed value with the raw bytes of one Python file. For
those bindings, preserve that historical path key as the raw file SHA-256 and
store the transitive identity under a separate `producer:<path>` key (or the
schema's explicit `*_producer_sha256` field). Replacing the raw value in place
silently breaks otherwise valid Java plans.

A producer-only manifest change may be rebound only by the owning writer after
it has proved exact source/declaration payload, exact compiler diagnostics and
counts, and the expected old binding. The library view and breakpoint writers
perform this narrow migration for their frozen baselines. They reject any body,
diagnostic, member, count or unrelated manifest change. Never edit a digest,
ratchet a baseline, or add a blanket metadata exception by hand.

## Checks

```sh
python3 tools/st_tooling.py check
docker/run.sh tooling-check
docker/run.sh build-scripts
docker/run.sh script-load-audit
```

The first command runs public Python/negative process tests and shell syntax
checks. The container tooling check also runs Java contracts without opening a
Program. `build-scripts` proves compilation, not OSGi loading;
`script-load-audit` exercises the real provider without running recovery.

For a changed analyzer, retain an ignored copy of its old source dependencies
and replay each version on the same Program:

```sh
docker/run.sh tooling-proof-audit /workspace/.st-local/baseline/scripts STPrototypeAnalyzer.java
docker/run.sh tooling-proof-audit /workspace/scripts STPrototypeAnalyzer.java
```

The runner uses an explicit source file and `-readOnly -noanalysis`, checks that
the Program modification number is unchanged, and prints its isolated output
directory. Compare complete proposal/audit/refusal payloads, not just totals.
Read-only analyzer acceptance does not validate a mutating applier's decisions.

For source changes, generate with the normal writer into an ignored candidate
and use the dedicated payload gate before publishing:

```sh
python3 tools/st_source_tree.py --output .st-local/source-candidate
python3 tools/st_tooling.py source-equivalence \
  --baseline src/ST.exe --candidate .st-local/source-candidate
```

The gate checks every manifest payload and exact function identity. Only the
generator identity in three specific metadata files and its derived file entry
may change; a new cast, declaration, function, audit fact or body byte fails.
Library projections remain separate trees with their own receipts and debt
gates. Rebuild changed producer-bound library reports through their writers;
never edit their hashes to silence stale-proof checks.

## Resource and failure contract

- `.env` configures `ST_JAVA_HEAP`, `ST_COMPILE_JOBS`, `ST_CONTAINER_MEMORY`,
  `ST_CONTAINER_CPUS` and `ST_TOOL_TIMEOUT_SECONDS`. It is ignored.
- The container memory limit includes native decompilers and compiler children,
  not just the JVM. Keep headroom above the Java heap. Do not run simultaneous
  heavy Program sessions merely because both have a read lock.
- Compiler/object-probe children have a 900-second default individual budget.
  A timeout fails the audit and kills the owned child group; it is not a clean
  diagnostic result. The budget is adjustable, not an acceptance threshold.
- Ordinary progress belongs in local logs. Failed logging is command failure;
  interrupted logs are not promoted as completed logs. Heartbeats do not prove
  a successful step and are not a reason for frequent agent polling.
- Keep raw profiles, host paths and timing logs under `.st-local/`. Retain only
  elapsed durations/counters in tracked engineering reports.

CI runs public contract tests without private binaries or the packed Program.
Actual Ghidra loading, accepted-snapshot proof replay, complete TU audits and
projection equivalence remain separate local gates. Ghidra/JDK major versions
and the base image are pinned; apt patch versions are not all individually
pinned. Record the actual versions for a benchmark rather than claiming an
identical toolchain on every rebuild.

The first implementation checkpoint was replayed locally against the accepted
snapshot: 305 Python tests, all 123 Java sources, real provider loading (111
scripts and 12 helpers), exact Prototype/DArray analyzer payloads, 339-file
source equivalence across 328 TUs, and a fresh 328/328 zero-diagnostic compile
audit. Snapshot verification retained semantic fingerprint
`03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`.
The current generated source manifest is
`39aa75403027efe2f7f8b45ea4e0574e753baf8c304f1ff6c7ed945da42d3761`;
the change from the accepted pre-refactor manifest is producer metadata only.
