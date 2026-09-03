# Tooling audit and refactoring roadmap

## Scope and acceptance boundary

This is an engineering audit and implementation plan, **not a recovery pass**.
It inventories every tracked Java/Python/shell file under `scripts/`, `tools/`
and `docker/`, reviews the main dependency and execution paths, profiles one
real read-only verification command, and exercises isolated failure cases.
It does not claim a line-by-line correctness proof of every heuristic.

The inspected code revision is `ac6f280248`. The accepted inputs remain:

| Input | SHA-256 |
| --- | --- |
| Program semantic fingerprint | `03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64` |
| Corpus manifest | `f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512` |
| Source manifest | `61783544f94bb833e902b34ef2b5c96d347db93e1dc34903319993af01ab6bdb` |

Q-057–Q-059 remain accepted. The 328 accepted game translation units have
zero compiler errors/warnings. The separate SAPP projection has 26 units,
18 compiling, 19 errors and 64 warnings. Q-066's first return trial did not
change either accepted baseline. Refactoring must not pretend to resolve this
remaining semantic debt or introduce hand-authored game types.

The initial audit changed no production code, Program, generated source,
receipt or checkpoint. The first implementation checkpoint recorded below was
then completed under exact proposal/source replay controls. The roadmap is a
separate `T-*` engineering track; recovery acceptance criteria remain in
[the recovery queue](recovery-task-queue.md).

## Inventory

Counts are physical lines, including comments and whitespace. Java categories
are filename roles, not a claim that every Java file is an executable script.

| Surface | Files | Lines | Observation |
| --- | ---: | ---: | --- |
| Java | 112 | 110,092 | 52 `*Analyzer`, 47 `*Applier`, 13 other files |
| Python production | 15 | 15,004 | source assembly plus compiler, closure and library tools |
| Python tests | 15 | 5,381 | 281 discovered tests pass |
| Shell | 4 | 1,244 | 1,047 lines in the container command dispatcher alone |
| **Total** | **146** | **131,721** | excludes generated C/C++, reports and binary artifacts |

Largest concentration points:

| File | Lines | Responsibilities currently coupled |
| --- | ---: | --- |
| `scripts/STDecompExport.java` | 13,235 | Program reads, fingerprints, decompilation, 70 normalization methods, corpus writing, quality/readiness reports |
| `tools/st_source_tree.py` | 9,926 | type declarations, symbol identity, exact source views, body transformations, game/library modes, source publication and readability checks |
| `scripts/STPointerShapeAnalyzer.java` | 5,025 | candidate discovery, aliases, geometry, proof decisions and reports |
| `scripts/STClassLayoutAnalyzer.java` | 3,929 | field evidence, competing layouts, nested types and proposal assembly |
| `scripts/STPrototypeAnalyzer.java` | 3,556 | machine scanning, propagation, SCC/cycle handling and proposals |
| `scripts/STAbiConsistencyAnalyzer.java` | 3,395 | ABI-domain evidence and proposal selection |
| `scripts/STLocalLifetimeAnalyzer.java` | 3,170 | High groups, anchors, provenance and proposal decisions |
| `scripts/STRecoveryPipeline.java` | 2,658 | ordering, convergence, caches, loading, transactions and diagnostics |
| `scripts/STLocalLifetimeApplier.java` | 2,527 | proof revalidation, split/application, reattachment and preservation |
| `tools/test_st_source_tree.py` | 3,730 | about 69% of Python test lines in one file |

The source generator alone is about 66% of production Python. Several methods
also need decomposition, not merely relocation: `_repair_exact_pointer_boundaries`
is 422 lines; `STPointerShapeAnalyzer.decide` is approximately 388 lines;
`STDecompExport.writePseudocodeArtifacts` is approximately 362 lines. These
counts identify review boundaries, not automatic extraction boundaries.

### Coverage by subsystem

`ST` prefixes and `Analyzer`/`Applier` suffixes are omitted in this map where
unambiguous. A family can consume another family's reports without belonging
to the same proof module.

| Subsystem | Inspected families/tools | Proposed boundary |
| --- | --- | --- |
| Ownership/provenance | DebugSymbol, SourceProvenance, Library, MethodOwner, VirtualMethod, Constructor, Destructor, ObjectFactory | ownership facts separate from names, convention and ABI |
| Types/layout | PointerShape, ClassLayout, ClassArray, AllocationRecord, InlineAggregate, GlobalRecord, GlobalAggregate, GlobalData, TypeFamily, TypeBootstrap, TypeLifecycle, ManualTypeAudit, RecursivePointee | exact storage facts, provenance and proposal policy |
| Containers/payloads | DArrayElement, DArrayPointerElement, DiscriminatedPayload, MessageHandler, MessageId, SwitchEnum | consumer-local views; no universal container retyping |
| Calls/values | AbiConsistency, CallsiteConvention, Prototype, PrototypeRepair, ReturnSemantics, ThunkPropagation, HiddenThis, LocalLifetime, CallResultView, PointerRoleRepair, CallableReceiver, UtilityFunction | machine CFG/def-use facts separate from accepted ABI decisions |
| Indirect calls | VTable, IndirectCall, IndirectCallsite, FunctionPointerField, FunctionPointerParameter | physical slots, stored callbacks and use-site overrides remain distinct |
| CFG/coverage/stack | ControlFlowLabel, JumpTableBoundary, UnclaimedCode, StackObject, StackOutputArray, ValueDomainClosure | anchored facts and explicit unresolved frontiers |
| Orchestration/acceptance | RecoveryLauncher, RecoveryPipeline, EvidenceLedger, AbiRegressionGate, ExportRegressionGate, PackedSnapshot | loading/execution, mutation barriers, verification and publication |
| Scoped library work | LinkSurfaceAnalyzer, LibraryEvidenceAnalyzer, LibraryBodyExport, LibraryBreakpointExport, LibraryControlFlowView, LibraryScope, LibraryViewFacts, LibraryReturnTrial/Applier | read-only scope/evidence, projection, rollback trial and explicit promotion |
| Python source/audits | source_tree, compile_audit, object_surface, q057_closure, q059_closure | one source writer; independent acceptance layers |
| Python library/linker | link_surface, library_scope/reference/views/breakpoints/boundary/return_trial/trial_compile/trial_report, x86_forwarding | verified artifacts, pure proof engines and thin command entry points |
| Host/container | run.sh, st-command.sh, build-scripts.sh, container-entrypoint.sh, Compose/Dockerfile | process contract, toolchain identity and resource budget |

## Findings, ordered by urgency

### F-01 — preflight confuses helper classes with runnable scripts

**Confirmed incompatible code path; fix before the next full pipeline.**

`STRecoveryPipeline.preflightScripts()` selects every top-level `ST*.java` and
calls `getScriptInstance()` on it. These current files are not `GhidraScript`s:

- `STLibraryScope`: an ordinary helper class;
- `STLibraryViewFacts`: an ordinary helper class;
- `STLibraryControlFlowView`: a `DecompInterface` subclass.

The installed Ghidra 12.1.2 `JavaScriptProvider` was inspected directly:
`getScriptInstance()` tests `GhidraScript.class.isAssignableFrom(loadedClass)`
and throws `GhidraScriptLoadException` otherwise. Thus successful `javac` of
all 112 sources does not establish successful full-pipeline preflight. No full
pipeline was launched just to reproduce this failure against the accepted DB.

Load/compile helpers as dependencies; instantiate only actual script classes.
Class inheritance, not a growing filename exception list, must distinguish
the two. Keep same-checkout source resolution and failures for genuinely broken
script/dependency loading. Include inherited scripts such as
`STLibraryReturnApplier` in the positive fixture.

### F-02 — log-writer failure can be reported as command success

**Reproduced in isolation.** `docker/st-command.sh:run_logged` captures only
`PIPESTATUS[0]`, dropping the `tee` exit status. A successful producer and an
injected log-writer exit code of 23 returned **0**, retaining an empty log.
The outer image-build logger has the same status-selection pattern.

This is separate from the already fixed shell-function `errexit` problem.
Preserve both statuses, fail closed on logging failure, and retain useful
failure diagnostics. Test producer failure, log failure, both failures,
interruption and signal cleanup. The 30-second heartbeat also left a captured
pipe open long enough for a 10-second isolated harness timeout; classify this
as a process-cleanup follow-up, not a measured 30-second cost on every run.

### F-03 — recursive verification repeatedly reconstructs the same snapshot

**Measured on the real accepted SAPP artifacts**, without Ghidra mutation:

```sh
python3 tools/st_library_boundary.py verify --scope recovery/ST.exe/libraries/OURLIB/SAPP
```

| Measurement | Result |
| --- | ---: |
| One profiled invocation | 25.08 s |
| Cumulative time inside TSV loading/parsing | 17.61 s |
| `scope.verify_plan` / `link.verify_inventory` invocations | 6 / 6 |
| TSV reader invocations | 126 |
| TSV row dictionaries materialized | 5,661,340 |
| Re-reads of `link_surface/edges.tsv` | 13, totalling 2,947,373 rows |
| Re-reads of `link_surface/symbols.tsv` | 12, totalling 1,483,740 rows |
| Calls to the shared `sha()` helper | 3,396 |

A second invocation with only reader counters took 21.57 s. These are local
observations, not a pinned-container benchmark or a prediction for a whole
pipeline. Cumulative times overlap; do not add the nested verifier times.

The chain runs through boundary discovery, breakpoint debt, reference context,
scope selection and linker verification. The same upstream proof is rebuilt
on several branches. This is a better first optimization than parallelizing
all analyzers or micro-optimizing SHA-256.

Use one command-scoped verified artifact context. Memoization must bind exact
content, tool/policy dependency identity and scope; a timestamp, an existing
file, or a historical `passed` string is insufficient. Derived rows must be
immutable or copied: current consumers enrich dictionaries in place.

### F-04 — utility and proof boundaries are mixed

Static duplicate-body screening found **193 groups** of Java methods of at
least five physical lines with whitespace-equivalent bodies in multiple files.
This is a candidate list, not permission to collapse all 193 implementations.

Examples:

- one TSV reader body occurs in 13 scripts; another variant in seven;
- one TSV escaping helper occurs in 28 scripts;
- `explicitParameters` occurs in 19 scripts;
- `directCalledFunction` occurs in 15 scripts;
- several SHA and TSV unescaping implementations repeat independently.

The TSV formats are not all identical: legacy escaped cells and the newer
quoted scope tables have different contracts. Preserve dialect, blank/trailing
cells, encoding, ordering, header validation and error handling explicitly.

Python has the inverse dependency problem: low-level IO, hashing and
`InventoryError` live in `st_link_surface.py`, imported by nine other production
modules. Source generation and library projection also call back into each
other through local imports. Extract small infrastructure APIs and pass
validated inputs to the generator instead of triggering verification from
constructors. Keep game and quarantined library transformation policies apart.

### F-05 — large scans have several different cost models

The code already has substantial optimization; do not replace it blindly:

- 31 analyzers have declared persistent/epoch caches in the pipeline;
- function export reuses bodies and has a separate analysis cache;
- eight Java files use `ParallelDecompiler.decompileFunctions`;
- there are 26 direct `decompileFunction` call sites in 20 files;
- `LocalLifetimeAnalyzer` disables unnecessary C rendering and batches results.

These are static call-site counts, **not** decompilations per run. Some major
analyzers are machine-only. `STPrototypeAnalyzer`, for example, can run up to
32 whole-function scans for propagation, with a further conservative cycle
rescan. Extract immutable instruction/call facts once and propagate changing
facts over a work queue; preserve its SCC and cycle-intersection semantics.

Memory pressure also needs instrumentation. `STDArrayElementAnalyzer` retains
all batch results, including `DecompileResults`, whereas `LocalLifetimeAnalyzer`
uses bounded chunks. Shared caches must not keep every `HighFunction` alive or
reuse it after Program mutation. Record worker count, native decompiler RSS,
heap, batch high-water mark and timeouts before choosing a budget.

### F-06 — scheduling contracts are distributed across code and prose

`STRecoveryPipeline` separately defines output/input maps, procedural stage
order, multiple bounded fixed-point loops, cache handling and status groups.
`docker/run.sh` and `st-command.sh` repeat command names; workflow docs repeat
the execution order. A new script can compile while missing a scheduling,
dependency, convergence or report contract.

Introduce a typed step registry with inputs, outputs, dependencies, mutation
domains, required barriers and declared result schema. First reproduce the
existing order exactly. Do not turn read-only execution into parallel Program
access or weaken auto-analysis settling and transaction ownership.

### F-07 — a file move changes proof identity, not just imports

`st_source_tree.py` records its whole-file hash as `generator_sha256`; library
manifests bind explicit tool lists and sometimes function source. The pipeline's
analyzer source key currently hashes the script file itself. Extracting shared
helpers therefore requires **transitive implementation dependency hashes**.

Without this, a move either invalidates much more than intended or leaves an
unchanged entry-point hash hiding a changed helper. Keep separate identities:

1. semantic Program/body dependencies;
2. exact producer implementation and policy dependencies;
3. presentation/analysis cache compatibility.

Do not bump a global function fingerprint just to reorganize code. Do not keep
an old producer hash after its implementation changed. Use a reviewed
old/new producer transition with identical generated payload and revalidated
proofs; regenerate tool-bound manifests through their writers when necessary.

### F-08 — the test pyramid and resource contract need strengthening

The 281 Python tests pass, but that does not cover the helper/preflight mismatch.
Java compilation, Ghidra/OSGi loading, machine proof behavior, transactional
application and accepted-corpus equivalence are separate gates.

There is no tracked CI workflow or project-level Python test/package config.
The tests use the standard library; introducing a package need not add external
dependencies. `CompileAudit.compile_one()` and the object probe have no child
process timeout. Compose controls JVM heap and compiler jobs but has no explicit
container memory/CPU cap or common Java/native-worker budget.

The Docker base digest and Ghidra archive are pinned, but apt-installed Python,
Clang and JDK patch versions are not individually locked. Record the actual
toolchain/image identity in local runs and bind compiler acceptance to it;
describe this as partial reproducibility, not an exact pin of every tool.

Documentation is also concentrated: `AGENTS.md` has 552 lines, the handoff
1,647, workflow 2,173 and recovery queue 1,356. Keep a short current-state index
and link authoritative domain rules/history. Do not drop ABI protections in a
cosmetic documentation cleanup.

## Target boundaries

These are architectural responsibilities, not instructions to immediately move
files into these paths or to convert the scripts into a Gradle extension.

```text
CLI / Ghidra script entry points
  |-- execution: scope, locks, cancellation, result, publication
  |-- artifacts: codecs, schemas, hashes, verified immutable inputs
  |-- machine facts: instructions, CFG, storage, calls, raw p-code
  |-- proof engines: ownership / ABI / lifetime / layout (separate policies)
  |-- proposals + transactional appliers
  |-- projection: ordered exact views -> corpus / source writer
  `-- independent gates: ABI / evidence / export / readability / compiler
```

Thin command/script facades preserve existing names, arguments, inferred paths
and output contracts. Shared infrastructure does not decide that a type is safe.
Proof engines return explicit evidence/refusal records; diagnostics only select
candidates. Appliers independently revalidate anchors, protection and baselines.

For Python, a small package such as `tools/sttool/` can contain `artifacts`,
`machine`, `source`, `library` and `gates`, with existing `st_*.py` files remaining
compatible entry points. Prefer composed input/policy objects over more
`SourceTreeGenerator` subclasses with side-effectful constructors.

For Java, prove helper loading in the existing Ghidra source bundle first.
`build-scripts.sh` currently selects top-level `ST*.java` with `-maxdepth 1`,
and preflight has the same flat assumption. Packaged/nested helpers need both
discovery paths and actual OSGi integration tests before files move. A compiled
extension is optional future work, not a prerequisite for modularization.

## Ordered implementation roadmap

All items below are **planned**, not completed by this audit. Keep infrastructure
refactors separate from changes to evidence rules and from Q-066 ABI proposals.

| Order | Work packet | Deliverable and acceptance |
| --- | --- | --- |
| **T-001 / P0** | Execution and loader contract | Fix F-01/F-02; runnable/helper distinction by loaded type, complete command/log status, cancellation/heartbeat cleanup; isolated negative tests and real Ghidra provider smoke; no Program changes |
| **T-002 / P1** | Verified snapshot context | One immutable context per library command, deduplicated scope/link verification and parsed tables; same proofs/reports, tamper/staleness rejection; instrument unique loads versus hits; measure against F-03 |
| **T-003 / P1** | Shared artifact contracts | Explicit legacy/quoted TSV codecs, canonical JSON/hash/path helpers, schema and result records, transitive producer dependency identity; migrate a small library slice first, not all scripts at once |
| **T-004 / P1** | Modular Python projection | Extract source lexing/identity, type emission, exact views, independent readability checks and publication; keep one writer and existing CLI; accepted game plus both library modes byte-equivalent apart from explicitly reviewed producer metadata |
| **T-005 / P1** | Java infrastructure extraction | Shared IO and exact neutral operand/call utilities with pure tests; convert one analyzer/applier pair and prove actual provider loading; no global base class containing unrelated evidence policies |
| **T-006 / P2** | Machine-fact index and bounded work | Profile representative analyzers; separate immutable facts from propagation; optimize Prototype worklist and bounded High lifetimes; same proposal/refusal sets, convergence result and mutation footprint |
| **T-007 / P2** | Exporter decomposition | Separate semantic fingerprints, decompiler adapter, ordered presentation passes, artifact writers and audits; exact pass order and second-pass idempotence; no unrelated body-cache invalidation |
| **T-008 / P2** | Declarative pipeline registry | Single validated step/command contract generates cache dependency declarations and execution plan; initial schedule identical; fixed points and ABI barriers explicit; missing producer/dependency/cycle tests |
| **T-009 / continuous** | Test, resource and documentation discipline | Layered check command/CI, toolchain manifest, subprocess budgets, no orphan workers, current-state docs index; introduced incrementally starting with T-001, not postponed until the end |

### First five bounded deliveries

1. **T-001:** repair loader/logging failures and demonstrate each failure fixture.
   Do not launch mutating `full-export` merely to test discovery.
2. **T-002:** optimize one command, `library-boundary verify`, then extend its
   verified context to return trials. Compare cold/warm runs and count parsed
   upstream tables. Prefer one load per immutable artifact per invocation;
   intentional independent before/after controls must remain independent.
3. **T-003:** establish artifact and implementation-dependency contracts with
   cross-language codec fixtures. Keep all current on-disk dialects readable.
4. **T-004, first slice:** extract source lexical/identity utilities and
   declaration emission before moving lifetime/indirect-call transformations.
   Split the corresponding tests along the same boundaries.
5. **T-005, first slice:** extract one Java IO/operand utility family, then
   validate standalone GUI script loading, headless loading and stale-proof
   refusal. Only afterwards expand the extraction to more analyzer pairs.

This sequence provides useful checkpoints before the riskier semantic-engine,
exporter and scheduler work. T-006–T-008 are not reasons to delay bounded Q-066
proof work once T-001–T-003 establish the safe infrastructure.

## Regression gate for refactoring

Add a dedicated **tooling equivalence gate**; do not replace any current gate.
The acceptance standard is stronger than “unit tests pass” or “C++ compiles.”

| Layer | Required check |
| --- | --- |
| Execution | producer/log/exception/timeout/signal failures cannot become success; reports and partial outputs are not promoted |
| Loading | compile all Java dependencies, instantiate runnable scripts only; verify Ghidra 12.1.2 source resolution and OSGi linkage |
| Artifact identity | deterministic ordering/escaping; producer dependency closure; negative tests for edited/truncated/missing/foreign/stale artifacts |
| Proof equivalence | exact same accepted and refused candidates, machine anchors, protection decisions and caller coverage; no new inferred facts during extraction |
| Program | read-only stages leave semantics unchanged; mutating-pair fixtures preserve transactions, rollback, protected state and confirming no-change behavior |
| Projection | compare whole-manifest address sets and all body/declaration payloads, not just a canary or total count; preserve library exclusion and provenance |
| Readability/ABI | existing per-address nonincrease, ABI fixtures and Q-057/Q-059 layers retain their independent authority |
| Compiler | accepted manifest's actual full TU count passes with zero errors/warnings; quarantined library diagnostic sets do not grow at any address |
| Performance | record wall elapsed durations, actual scan/decompile/parse counts, cache misses by reason and peak memory; no universal wall-time threshold from one laptop profile |
| Publication | only writers publish rebuilt tool-bound artifacts; semantic snapshot verification is required if a Program mutation occurs; no new checkpoint for a documentation-only refactor |

Use two distinct fixture classes: generated synthetic x86/negative inputs for
fast public CI, and local accepted-snapshot replay with private binary/Program
access. Do not upload original binaries, local run histories or credentials.
Synthetic fixtures should exercise complete CFG branches, partial registers,
aliasing, protected types, changed helper code and mutation epochs—not only
happy-path parsing. Validate shared codecs against the same bytes in both Java
and Python.

A successful structural move should preserve generated payload byte-for-byte.
If tool hashes change, enumerate the exact metadata-only differences and replay
the affected proof chain; never blanket-ignore manifests or automatically
replace the accepted baseline. Test fresh generation and cached re-normalization
separately, including a confirming second pass.

Keep raw profiles, host paths, compiler output and run logs under ignored
`.st-local/`. Tracked measurements may contain elapsed durations and counters,
not wall-clock run timestamps.

## Explicit non-goals

- No mass rewrite, formatting sweep, universal “heuristic engine” or new manual
  semantic types to make a module boundary convenient.
- No weakening manual/imported/USER_DEFINED protection, caller coverage,
  physical-vtable rules or per-address regression checks.
- No full-corpus `HighFunction` cache, cache reuse across Program mutations, or
  uncontrolled parallel appliers.
- No complete C++ parser migration before bounded lexical/pass extraction;
  raw Ghidra pseudocode is not yet valid ordinary C++ input.
- No deleting legacy adapters merely because the current accepted snapshot is
  clean. Require a versioned input contract and tested migration first.
- No renaming generated output paths, changing script entry-point names, adding
  arbitrary casts/stubs, or editing `src/ST.exe` by hand.
- No reopening Q-057–Q-059 and no starting SDL/runtime/whole-library work as
  part of this tooling cleanup.

## First implementation checkpoint

This checkpoint deliberately separates completed contracts from the remaining
high-risk decomposition. It changes no recovery evidence rule and adds no game
type, address exception or Program mutation.

| Packet | Implemented now | Remaining bounded work |
| --- | --- | --- |
| T-001 | Loaded-type helper/script distinction, exact source resolution, real provider audit, producer/logger status and owned signal cleanup | keep provider smoke in every Ghidra upgrade gate |
| T-002 | One content-sealed verification context, immutable/copy-isolated parsed inputs and completed proof reuse across scope/reference/view/boundary/return verification | retain cold accepted-scope measurements as the corpus grows |
| T-003 | Explicit quoted/legacy artifact codecs and transitive Python/Java implementation identity with source-inventory tamper checks | migrate duplicate Java codecs only one evidence family at a time |
| T-004 | Stable 81-line CLI over source identity/types/calls/storage/readability/publication modules; one transactional writer | replace broad mixin state with reviewed narrow context objects only with another exact payload control |
| T-005 | Neutral IO/call/parameter utilities and the Prototype analyzer/applier as the first migrated pair; provider and proof replay fixtures | migrate further pairs only when their dialect and operand semantics match exactly |
| T-006 | One unchanged-Program machine index for repeated Prototype scans; DArray retains primitive token facts rather than all native High results; scan counters | incremental Prototype work queue and other bounded High consumers still require exact proposal-set controls |
| T-007 | Owned decompiler adapter, transactional artifact helper and a first pure/idempotent text-pass module | semantic CFG fingerprints and large audit writers remain in `STDecompExport` until dedicated replay fixtures exist |
| T-008 | Validated cache input/output registry with explicit previous-epoch feedback plus one host/container command registry | procedural fixed-point schedule remains authoritative; do not auto-sort it before modeling every ABI/transaction barrier |
| T-009 | Public layered check, Java neutral fixtures, source payload gate, split source tests, subprocess timeouts/group cleanup, CPU/memory configuration and docs index | accepted-Program replay and full compiler/library gates remain local because private inputs cannot enter CI |

The words “remaining” above are intentional. Moving the rest of T-006–T-008 in
one mechanical patch would couple evidence policy to architecture and violate
this roadmap's equivalence requirement. Each is now a smaller independently
gated follow-up rather than an unbounded rewrite.

## Initial audit validation

- All 146 tracked Java/Python/shell files inventoried; main execution,
  verification, cache, source/export and representative proof paths inspected.
- 281 Python unit tests passed on the host; this is not a new Windows ABI audit.
- Real boundary verification passed in the profiling and reader-count runs.
- Log-writer failure reproduced without accessing the Ghidra Program.
- Installed Ghidra provider bytecode confirmed the helper/script distinction.
- No full headless pipeline, source regeneration or snapshot publication was
  performed; they are unnecessary for this documentation-only deliverable.

The implementation therefore started at **T-001**, rather than by moving the
largest files first.

## First implementation checkpoint validation

The first checkpoint now implements the bounded slices listed above. It did
not change the accepted Program, recovery evidence rules, corpus bodies or game
source payload. Validation against the frozen pre-refactor checkout produced:

- 305 Python contract and negative-process tests plus all pure Java contracts;
- all 123 current Java sources compiled against Ghidra 12.1.2/JDK 21;
- real Ghidra provider loading of 111 runnable scripts and 12 helper classes;
- byte-identical five-file Prototype and DArray analyzer outputs on the same
  read-only Program, including accepted/refused proposal sets and proof rows;
- a whole-tree source equivalence pass over 339 manifest files and all 328
  translation units. Only the transitive generator identity and its derived
  metadata entries changed; function bodies, declarations and audit payloads
  are byte-identical;
- a fresh 328/328 compile audit with zero errors and zero warnings;
- a verified packed checkpoint with semantic Program fingerprint
  `03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`
  and packed SHA-256
  `2d6aa66b08646c9fb581b721efcda59ca6588aa01e4ced057559be965272f1d3`;
- the complete quarantined SAPP chain replayed without widening its accepted
  meaning: raw reference 5/26 TUs (68 errors, 46 warnings), storage views 7/26
  (41 errors, 64 warnings), resumable-breakpoint projection 18/26 (19 errors,
  64 warnings), and the bounded rollback/clone return trial passed while the
  accepted Program remained unchanged.

The regenerated source manifest is
`39aa75403027efe2f7f8b45ea4e0574e753baf8c304f1ff6c7ed945da42d3761`;
the accepted corpus manifest remains
`f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`.
This manifest transition is implementation identity, not a semantic recovery
change.

T-006 through T-008 remain deliberately partial as shown in the checkpoint
table. Continue them one evidence family at a time with exact old/new replay;
do not infer that the successful infrastructure checkpoint authorizes a broad
proof-engine or scheduler rewrite.

## Second implementation checkpoint

The next bounded slice keeps the same accepted Program and corpus while making
the three remaining high-risk packets independently testable:

- **T-006:** `STPrototypeAnalyzer` now retains immutable per-function
  contributions during one unchanged Program epoch and rescans only functions
  whose exact inferred-boundary seeds changed. Its SCC intersection and cycle
  rescan remain authoritative. On the accepted Program the seven propagation
  scans examined 8,186 function contributions and reused 27,059; all five
  proposal/audit payloads were byte-identical to the frozen analyzer.
- **T-007:** the exact canonical and legacy padded-call-fixup function cache
  digests are composed by the pure `STExportFingerprint` helper. Program/CFG
  dependency discovery remains in the exporter. A full corpus export reused
  10,407/10,407 function records and 5,035/5,035 quality-analysis entries; the
  accepted corpus manifest stayed
  `f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`.
- **T-008:** analyzer artifact dependencies now distinguish ordinary inputs,
  explicit external producers and previous-epoch feedback. Missing producers,
  undeclared cycles and ambiguous output ownership fail neutral contract tests.
  The ABI-refresh fixed point is the first execution slice whose exact pair,
  gate and finalizer order comes from a validated declarative plan; the existing
  pipeline still owns transactions, settling, evidence and convergence.

The ABI transition used to accept the earlier `STBoatC::StopMove` correction
was also removed after its candidate became the accepted baseline. The normal
accepted-refresh gate now has zero errors and zero warnings. This is lifecycle
cleanup required by the existing policy, not a new ABI change.

The real provider replay also exposed a Ghidra source-bundle lifetime edge:
loading a changed sibling source can invalidate the currently running script's
old bundle wiring before one of its compiler-emitted nested classes is first
resolved. Pipeline/runtime-loader nested classes are now resolved before the
provider preflight. `script-load-audit` repeats that order and then resolves the
same nested classes again after every source has loaded, so this failure cannot
silently return as a late first-step `NoClassDefFoundError`.
Enum-switch dispatch in the running pipeline is forbidden for the same reason:
`javac` otherwise creates an undiscoverable lazy `$1` switch-map class. The Java
contract build rejects such a compiler-synthetic pipeline class.

An unrelated cache-lifecycle defect found by this replay is fixed as well.
`corpus-export` used to replace the ignored semantic analyzer cache with an
empty file because that mode intentionally produced no analyzer stamps. A mode
which runs no cacheable analyzer now preserves the prior content-bound cache;
stale entries still fail their Program/source/dependency/artifact checks at the
next consumer.

The Java contract harness compiles the complete current `ST*.java` source set
against the pinned Ghidra classpath instead of maintaining another helper-name
list. Heavy exact machine p-code tables under `recovery/**/machine/pcode.tsv`
are now Git LFS objects. Smaller review tables, generated source and ordinary
manifests remain normal Git text so diffs and local tooling stay useful.

The confirming replay is complete. `abi-refresh` reached zero mutations, then
`corpus-export` retained its four validated analyzer-cache entries byte-for-byte,
reused 10,407/10,407 function records and 5,035/5,035 quality entries, and kept
the accepted corpus manifest. The regenerated 328-unit source tree passes the
328/328 warning-free compile gate, the provider audit reports 111 scripts plus
14 helpers, all 306 Python tests and the complete Java-source contract build
pass, and snapshot verification reproduces the accepted semantic fingerprint.

The replay also found a runner-level false success: Ghidra can log a failed
database save after a successful script while returning process status zero.
Both mutating recovery and `run-script` commands now scan their complete
headless diagnostic stream and fail on either Ghidra save-failure form. The
expected call-result cleanup restart remains distinct and is allowed only when
no save failure occurred.

The next bounded T-004/T-009 optimization avoids a demonstrated no-op cost
without moving source semantics. Before invoking the sole game source writer,
`st_source_reuse.py` verifies the passed receipt, corpus manifest, transitive
generator digest, exact input hashes, ownership marker, complete 339-file set,
sizes and payload hashes. Independent library projections are excluded. A
single mismatch falls back to the ordinary transactional full generation; the
fast path never repairs, rewrites or accepts a partially generated tree. The
accepted tree now reuses in roughly five seconds instead of repeating the
observed 22-minute render, with an unchanged source manifest.
