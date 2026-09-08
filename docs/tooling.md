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
| Artifact inventories | existing library validators | `sttool/artifact_inventory.py`: exact recursive byte inventories and safe paths, without importing recovery or source writers |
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

Global-word candidate search indexes exact identifier spellings instead of
scanning the full image symbol set through every function. Its lexical index
is invalidated by complete mapping comparison, including same-size in-place
edits; non-identifier names retain the original literal search. Type decisions
are still evaluated from the current emitter, not cached as evidence.
`code_mask` retains at most eight exact immutable input/output strings. A text
edit misses the cache; this does not cache a Program, type or recovery result.
Both optimizations retain the complete 339-file source-payload equivalence
gate, including audit facts. Keep profiling logs and timing probes local.

## Producer identity and compatible bindings

A facade's implementation identity is the sorted transitive closure of its
repository-local Python imports or Java helper dependencies. Editing a helper
therefore invalidates every artifact whose producer actually depends on it.
This identity is separate from semantic Program and function fingerprints.

The generated **game** tree is the one mode-specific exception to the default
full-facade import closure. `sttool/source_identity.py` includes the facade
bytes, its own profile algorithm and the complete closure of every reachable
local import, except the two exact lazy library imports in the CLI library
branch and the named compatibility lookup. An eager or differently guarded
explicit library import refuses that profile. Imports found inside a shared
implementation are never filtered, even when they lead back to library code.
Library projections keep the historical full-facade producer identity and
their separate input/header bindings.

The facade no longer imports the library adapter during a game invocation.
Explicit imports, star imports and `dir()` retain the compatibility surface.
Tests require library-leaf changes to invalidate library projections without
invalidating the game; shared implementation, facade and newly resolved shared
imports must invalidate the appropriate full closure. Real imports run in a
fresh interpreter to check that the game path does not load the library module.
This is dependency separation, not a path allow-list or permission to hide a
changed body, declaration, source input or compiler result.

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

GitHub's `Tooling contracts` workflow runs the same container `tooling-check`
entry. It builds the repository's Compose image, which supplies checksum-pinned
Ghidra, JDK and the compiler fixtures; installing only a host JDK is insufficient
for the Java contracts. CI does not hydrate/open a Program, fetch LFS payloads,
compile the game or publish artifacts. The runtime container has no network,
repository credentials or write access to `.git`; image construction needs the
ordinary package/Ghidra downloads. A local container pass is not proof that a
new remote Actions invocation has succeeded.
Every fresh hosted runner currently builds that image; there is no cross-run
image cache. This adds setup time but avoids a second, incomplete CI toolchain.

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

The same equivalence command accepts library reference/control manifests using
the full library producer profile. Their `audit/summary.json` has no producer
field and must stay byte-identical; it receives no metadata exemption. Both
versions must use the same inputs, projection mode, membership and ownership.
Generate an old implementation and its candidate against one current sealed
scope; an unrelated corpus rebind cannot substitute for that comparison.

For a renderer-only library change, `st_library_renderer_equivalence.py`
accepts a retained baseline `tools/` tree under `.st-local/` and a fresh ignored
output directory. It requires the complete producer closure to differ only in
`sttool/source/library.py`. Current verified input readers serve both versions;
the old renderer receives the independently derived identity of its actual
old-module/identical-shared-code combination. Missing or changed shared
dependencies refuse the experiment. This avoids loading stale input validators
merely to compare a renderer, without rebinding a receipt or weakening payload
equivalence. The completed control retains all 40 library payloads / 26 TUs.

An intentional restoration of an omitted calling convention is not byte
equivalence. Use the separate [source ABI transport gate](source-abi-transport.md)
to prove only exact metadata-bound attribute insertions, then the full compiler
controls and native COFF negative fixture. Do not weaken the refactor gate or
treat unknown/unsized varargs declarations as accepted Windows ABIs.

## Resource and failure contract

- `.env` configures `ST_JAVA_HEAP`, `ST_COMPILE_JOBS`, `ST_CONTAINER_MEMORY`,
  `ST_CONTAINER_CPUS` and `ST_TOOL_TIMEOUT_SECONDS`. It is ignored.
- The container memory limit includes native decompilers and compiler children,
  not just the JVM. Keep headroom above the Java heap. Do not run simultaneous
  heavy Program sessions merely because both have a read lock.
- Compiler/object-probe children have a 900-second default individual budget.
  A timeout fails the audit and kills the owned child group; it is not a clean
  diagnostic result. The budget is adjustable, not an acceptance threshold.
- Compiler regression baselines are checked before the first TU is compiled:
  schema, actual compiler version, error limit and warning policy must match.
  The final per-address gate repeats that same comparison; early refusal does
  not replace the diagnostic comparison or authorize a new baseline.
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
source equivalence across 328 TUs, and a fresh 328/328 zero-error compile
audit. Snapshot verification retained semantic fingerprint
`03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`.
The generated source manifest at that checkpoint was
`39aa75403027efe2f7f8b45ea4e0574e753baf8c304f1ff6c7ed945da42d3761`;
the change from the accepted pre-refactor manifest is producer metadata only.

The second bounded checkpoint adds three contracts without changing recovery
policy:

- Prototype propagation caches immutable per-function contributions only inside
  one analyzer invocation and invalidates them from exact inferred-seed reads.
  Never persist this cache across a Program mutation.
- `STExportFingerprint` composes the exact per-function body-cache key while
  `STDecompExport` still discovers Program, CFG, datatype and call dependencies.
  Changes to unrelated global types therefore do not invalidate a function
  whose complete dependency input is unchanged.
- `STPipelineRegistry.ABI_REFRESH` is the first declarative execution plan.
  Registry validation rejects missing artifact producers, undeclared dependency
  cycles, duplicate outputs and missing pair sources. `STRecoveryPipeline`
  continues to execute the plan and retains transaction, auto-analysis, ABI-gate
  and convergence authority.
- Ghidra provider preflight resolves the running pipeline's and loader's nested
  runtime classes before loading changed sibling sources. The provider audit
  rechecks those classes after the complete source bundle has loaded; a stale
  OSGi wiring failure is therefore a hard loading failure, not a surprise at
  the first pipeline step. The contract build also rejects compiler-synthetic
  numeric pipeline classes such as the lazy enum-switch `$1` table.

Accepted-snapshot replay retained the corpus manifest
`f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`;
all 10,407 function records and all 5,035 quality entries were reused without
decompilation. The ABI gate has zero errors and warnings after removing its
already-consumed transition record.

An export-only mode which creates no analyzer stamps preserves the existing
ignored semantic analyzer cache. It must never publish an empty replacement;
each retained entry is still revalidated against Program semantics, transitive
source identity, declared input digests and exact output digests before reuse.

Git LFS is intentionally narrow: the packed Program, recursive decompiler
JSONL, and `recovery/**/machine/pcode.tsv` use LFS. Do not add whole generated
directories to LFS; ordinary TSV/JSON reports and generated C++ need useful
text diffs and are not opaque binary assets.

The completed replay confirms 328/328 zero-error translation units, 306
Python tests, the full 125-source Java compilation, 111 provider-loaded scripts
plus 14 helpers, and a matching packed-snapshot semantic fingerprint. The
four-entry analyzer cache survived a corpus-only export byte-for-byte; the
export reused all 10,407 function records and all 5,035 quality entries.

Warning-accounting correction: these historical default compiler reports did
not include warnings. The later Q-066 warning-inclusive control reproduces
1,477 warnings in the exact predecessor source and the accepted return-only
candidate, with byte-identical complete diagnostics. Do not call the default
audit warning-free. See `library-accepted-epochs.md` for the additional
per-address warning nonincrease control; the existing error gate is retained.

Do not trust the headless process exit code by itself for mutating commands.
Ghidra 12.1.2 can emit `Error during analysis: File error during save` after a
successful script and still exit zero. `run_recovery` and `run_script` retain
the complete diagnostic stream and turn both known save-failure forms into a
hard failure. A call-result cleanup restart is accepted only when that save
guard is clear.

`docker/run.sh source-tree` has a content-bound no-op path for the accepted game
tree. It checks the receipt, corpus and transitive producer identities, every
declared input, the ownership marker, the exact 339-file set and every size/hash
before skipping generation. A missing, edited, extra or symlinked payload is a
cache miss and invokes the normal transactional writer. The independent
`src/ST.exe/libraries/` subtree is deliberately outside this reuse decision.
