# Recovery task queue

This queue is ordered by dependency and risk. It deliberately starts from the
last accepted repository state rather than from a rejected Ghidra Program.
Generated `recovery/` or `decomp/` output is evidence, not an implementation
surface.

## Tooling engineering track

The whole-tooling audit and ordered `T-001`–`T-009` refactoring plan live in
[tooling-refactor-roadmap.md](tooling-refactor-roadmap.md). The first bounded
implementation is described in [tooling.md](tooling.md): provider loading and
logging are fail-closed; library verification has a command-local content seal;
source assembly has one facade/writer over responsibility modules; neutral Java
facts, transitive producer identity, cache/command registries, subprocess
budgets and a payload-equivalence gate are in place. This engineering track is
not a semantic-recovery acceptance criterion. Higher-risk proof-engine and
exporter decomposition remains staged behind exact old/new proposal and source
payload comparisons.
Q-057–Q-059 remain closed; Q-066 remains in progress at the state recorded below.

The first tooling checkpoint passed its full local replay: 305 Python tests,
123 compiled Java sources, real loading of 111 scripts and 12 helpers, exact
old/new Prototype and DArray analyzer payloads, 339-file source equivalence,
328/328 game TUs with zero errors, and semantic snapshot verification. The
default compiler report omitted warnings; the later Q-066 controls retain
1,477 existing warnings without increase.
The regenerated source manifest
`39aa75403027efe2f7f8b45ea4e0574e753baf8c304f1ff6c7ed945da42d3761`
differs from the accepted pre-refactor manifest only through transitive producer
metadata. It is not a new recovery acceptance state and does not close Q-066.

## Historical safety rollback baseline

- Commit: `39097bd736` (`Infer callback fields and exact inline aggregates`).
- Program semantic hash: `27b2e1eb234982f047ed62f60bc77e1a7bde68397a9bbe5e0b2e1686a4b2fed8`.
- Corpus manifest: `0a9c405fb2858d7ddd0391cf876f8bc621dcccaeedbe32d91951e5beeb4e8628`.
- Export receipt: `passed`, with 10,392 internal functions, 5,712 bodies,
  2,409 typed recovered-vtable slots, zero failed bodies, zero hard regressions,
  and zero warnings.

The post-baseline candidate is rejected. It must not be used as a Program,
proposal, corpus, or regression baseline. Its additional
`TLOBaseTyDispatchVTable` replaced the physical class vptr type and produced
lost stack arguments, false narrow returns, `extraout_*`, and `in_stack_*`
artifacts.

## P0 — restore and protect the baseline

### Q-000 Restore the accepted repository and Ghidra Program

- Close Ghidra and verify that no process holds the project.
- Restore the packed project checkpoint, scripts, recovery output, corpus, and
  documentation from `39097bd736`, then hydrate a fresh local project.
- Remove or quarantine untracked files belonging to the rejected experiment.
- Open the restored project and verify the Program semantic hash before running
  an applier.
- Exit criterion: the working corpus has the accepted `passed` receipt and only
  intentionally authored queue/test changes differ from the baseline.

### Q-001 Add a small ABI regression fixture set

Status: implemented in `STAbiRegressionGate` with data-driven rules and exact
reviewed transitions. Two Ghidra runs compiled all 81 scripts and exposed a
false raw-versus-normalized artifact comparison on an unchanged accepted
Program. Token metrics now use an automatically generated raw fixture baseline
bound to the accepted manifest, fresh Program semantic fingerprint, policy
hash, and decompiler profile. Confirmed by completed run
`d395e3ebb9d434e2851255a8381c90e69559f2bd78545b9b13cb13d600c4ef90`:
all ABI phases and the broad export gate passed, the raw baseline was verified,
and the Program semantic hash remained at the accepted value.

Before reintroducing an ABI-mutating heuristic, compare the following bodies
against the accepted corpus by stable address:

| Address | Required invariant |
| --- | --- |
| `00497E00` | no duplicated/foreign receiver and no new `extraout_ECX` |
| `0047C050` | slot `F8` retains its full-word return; no `CONCAT31` growth |
| `0041F3B0` | slots `0C` and `7C` do not acquire guessed narrow returns |
| `004B8C80` | virtual calls retain their final explicit stack argument |
| `004E0830` | virtual calls do not turn arguments into `in_stack_*` inputs |
| `004952E0` | protected boolean CFG return is not widened from provenance alone |
| `005F0A30` | no `unaff_*`, `in_stack_*`, or return-width growth |
| `005EF470` | uncertain virtual ownership remains review-only |
| `005EF7A0` | protected return ABI is not rewritten from a generic family vote |

The broad export gate remains authoritative; these fixtures provide an earlier,
cheaper failure.

### Q-002 Isolate risky Program mutations

Status: superseded by the verified packed-checkpoint/local-project workflow.
Do not create or maintain an unmanaged second working project. Source-bundle pinning,
analyzer/applier separation, ABI barriers, run archives, and transactional
corpus export provide the automated isolation used here. A new risky ABI
heuristic must remain proposal-only until those gates cover it; the pipeline
must stop before later broad consumers when a barrier fails.

- Keep candidate recovery/corpus output separate until its export gate passes.
- Promote the candidate only after the semantic diff and per-address fixture
  diff are reviewed.

## P1 — remove the demonstrated ABI hazards

### Q-010 Keep dispatch interfaces out of class vptr fields

Status: implemented and runtime-confirmed by accepted run `c67bb0...`. New
dispatch interfaces and their tail signatures are emitted as `apply=0` audit rows.
`STIndirectCallApplier` refuses old `create_dispatch_vtable`, synthetic-dispatch
slot, and obsolete hard-coded `create_base_vtable` proposals even if an old TSV
still says `apply=1`. The accepted historical `STGameObjCDispatchVTable` is not
automatically removed: replacing it requires a separately gated migration that
preserves the useful tail-call evidence without changing the physical class
vptr ABI. All ABI barriers and the broad export gate passed, the Program semantic
hash stayed unchanged, and all accepted typed physical vtable slots remained
intact.

- A class vptr must continue to point to a physical vtable type.
- A synthetic union/dispatch view may be emitted as audit metadata, but must not
  replace the physical vptr or its slot `FunctionDefinition`s in Ghidra.
- Do not infer a common slot ABI merely from equal offsets in derived tables.
  Require compatible physical target ABIs and preserve the concrete receiver.
- Add an applier-side refusal so an old proposal cannot install a dispatch view.

### Q-011 Make return repair evidence-only

Status: implemented. The current repair-only pass has no pending mutation;
non-leaf void and forwarding decisions use whole-CFG caller/return evidence,
and boolean source domains remain review-only unless ABI width is independently
proven.

- Never migrate a protected `bool`/narrow return to `undefined4` because an old
  script comment says that propagation was unsafe.
- Require whole-CFG EAX evidence for non-leaf `void`, forwarding, or width
  changes. Unresolved paths remain unknown.
- Same-width signedness disagreement on generated fields is review-only; it
  must not oscillate through `undefined`.

### Q-012 Separate virtual-method ownership, name, and ABI

Status: implemented conservatively. The virtual-method and method-owner reports
keep all automatic name/owner/convention changes disabled at the accepted
checkpoint, while shared and multi-owner targets remain explicit review rows.
Physical slot typing does not by itself rename or re-home the target function.

- A recovered physical vtable slot may prove hidden ECX without proving a class
  name or semantic method name.
- Ownerless/shared targets stay neutral and review-only unless every physical
  caller agrees on receiver adjustment and stack cleanup.
- No automatic class ownership for a target which leaves incoming EAX/ECX
  semantics unresolved in its own body.

## P2 — reintroduce infrastructure independently

Status: all six infrastructure items are present in the current pipeline. Their
runtime evidence is retained per run. Accepted run `7f9676d...` reused 11
persistent and nine current-epoch analyzer results and completed in 317.510
seconds. It exercised the run-local epoch rebase after an idempotent transaction
advanced only Ghidra's volatile modification counter. The callback-field
machine prefilter reduced that analyzer from
166.613 seconds to 2.300 seconds by skipping 1,138 call-only decompiles.

Each item starts from the accepted source, compiles all scripts against Ghidra
12.1.2/JDK 21 into a temporary output directory, and gets its own narrow runtime
validation. Do not land them as one source bundle.

1. Source-bundle hash pinning while the pipeline is running.
2. Whole-corpus transactional export and `incomplete` receipt handling.
3. Stable body-analysis cache identity.
4. Pipeline elapsed-time display without wall-clock timestamps in artifacts.
5. ABI/global barrier scheduling which prevents broad decompilers from running
   in an already-obsolete Program epoch.
6. Analyzer idempotence checks: `changed=0` must not advance the semantic or
   volatile modification counters.

Any repeated expensive analyzer with no relevant upstream mutation is a
scheduler defect. A step-count increase over the accepted pipeline must identify
the exact mutator which required it.

## P3 — reintroduce semantic recovery one layer at a time

These candidates remain useful, but none is allowed to carry state from the
rejected Program.

1. Strong typed forwarding from an unsized Ghidra return placeholder, with a
   protected caller boundary and full wrapper CFG proof.
2. Receiver-unused physical vtable targets as hidden-ECX calls, with `RET n`
   counting only explicit stack bytes.
3. DArray creation with a neutral callback field; do not specialize the utility
   ABI from one consumer.
4. Concrete `T **` loads rooted in one proven generated global record.
5. Allocation-backed consumer-local packed records with an exact fixed-copy
   span; allocator returns remain neutral. Status: implemented and accepted by
   full-export run `3619c3f6f942...`. The machine scan found 458 allocation roots in 237
   functions, 82 returned roots, nine exact returned fixed-copy records and no
   overlap/manual-baseline conflicts. All nine applied once and the confirming
   pass reports `unchanged=9`; every ABI phase and the broad export gate passed.
6. Recursive linked pointee and nested-structure inference from matching
   nonzero geometry at root and recursive depths. Status: implemented and
   accepted by full-export run `da57bbf2063b...`. The first automatic row is keyed to one generated
   owner-field identity, combines two independently recovered partial views into
   a 76-byte node with seven nonzero fields, and proves the self-link from repeated
   traversal sites. The first apply reports `applied=1`; the confirming pass
   reports `unchanged=1`. A generic class-layout precedence rule preserves this
   hash-owned node over `void *` evidence, and three subsequent class-layout
   applications all report `updated=0`, `unchanged=112`. All ABI and export
   gates pass. The follow-up generated-layout and SSA-lifetime layer is accepted
   by full-export run `4867017fb370...`: exact adjacent reinterpret clusters and
   fixed-index generated tails refined 28 targets on the first pass, then
   converged without further pointer-shape changes. Recursive field
   load/store/address/cast anchors split five groups in `006DDD50`; restricted
   passes converged `2 -> 1 -> 1 -> 0`, and the complete confirming pass made no
   changes. The former `undefined4 ******` towers now render as the recovered
   node and `->next`. One inseparable `Node *`/`Node **` group remains
   review-only. All ABI gates and the broad gate pass; the latter reports three
   expected stage-transition warnings and no hard regression.
7. Export-only presentation rules (`nullptr`, exact binary32 literals, closed
   cursor idioms, x87 survivor spelling), each proven bit- or address-exact.
8. Function-pointer stack parameters from complete exact direct-callsite
   coverage plus a same-parameter indirect call, with at least two target sites,
   unanimous machine ABI, and cdecl caller-cleanup proof. Source is implemented;
   accepted run `85fe7d...` compiled and exercised it with complete CFG
   reconstruction for all 67 candidate callsites, 25 review rows, and a passed
   export gate. A generic-type predicate bug misclassified `undefined *` as
   concrete and suppressed every automatic row. Accepted run `7f9676d...`
   confirms the symmetric predicate fix: five complete rows are installed and
   the confirming pass reports `unchanged=5`, `conflicts=0`; every ABI barrier
   and the broad export gate passed.
9. Element-scaled pointer offsets and consumer-local views of heterogeneous
   loader results. Status: implemented and accepted by full-export run
   `8538b1d383ad...`. The analyzer now distinguishes `T * + n` from
   `(int)pointer + n`, retries transient decompile failures, and keeps newly
   exposed broad geometry review-only. Three single-call loader consumers
   received local 16-byte views with the observed `int` at `+0x0c`; the shared
   loader prototype remained protected and unspecialized. The first pass made
   seven type/local operations across four enabled targets; the confirming pass
   reports `target_apply=0`, `anonymous_types=0`, and `failures=0`. Export-only
   exact structural-copy and row-major grid normalizations then passed every ABI
   barrier and the broad gate with no hard regression.

For every item: analyzer-only proposal review, one applier pass, one confirming
pass, fixture diff, then broad regression gate. A failed item is reverted as a
unit before testing the next one.

## P4 — remaining broad recovery clusters

The accepted corpus contains the following concrete debt:

| Issue | Occurrences | Functions | Next evidence source |
| --- | ---: | ---: | --- |
| `undefined_type` | 18,286 | 3,651 | definitions, consumers, ABI-width families; compatibility spelling is now available |
| `raw_pointer_offset` | 2,169 | 1,007 | cross-function pointer families and complete records |
| `raw_indirect_call` | 1,888 | 775 | stored callback targets and physical vtable slots |
| `packed_or_unaligned_piece` | 0 raw partial tokens | 0 | exact exported pieces now use audited runtime helpers; semantic packed-member refinement remains |
| `return_width_artifact` | 292 uses | 103 | whole-CFG EAX/x87 and caller-consumer evidence; declarations are no longer double-counted |
| `unresolved_register_input` | 474 | 133 | boundary ABI, SEH/setjmp, and true live-ins |
| `dynamic_array_indexing` | 76 | 39 | per-owner DArray element descriptors |
| `flattened_global_record_array` | 36 | 17 | exact member identity inside proven record arrays |

### Q-044 Build a measurable C++ extraction boundary

Status: implemented and accepted. `STDecompExport` now emits
`compile_readiness_summary.json` and address-stable
`compile_readiness_issues.jsonl`, independently of the semantic quality audit.
The generated `pseudocode_runtime.h` supplies exact-width decompiler scalar and
calling-convention compatibility, opaque unresolved callable values, byte-safe
`CONCAT`/`SUB`/carry helpers, read/write lvalue pieces, read-only literal pieces,
and typed byte-offset fields. The final three `"literal"._offset_width_` forms
are gone; the corpus has zero residual Ghidra partial-piece syntax.

The compatibility layer covers 34,786 occurrences and compiles as a C++17
header. It deliberately leaves every use in the readiness inventory and does
not promote a byte offset to a class field. The example ownerless receiver at
`00717910` now uses `STField<RecoveredSourceFamily_dibcopy *>(this, 0x28)`:
the member value type is proven, while the receiver identity is not. A broad
database receiver-record experiment was rejected after the ABI gate reported
22 hard downstream regressions; no part of that mutation was retained.

The accepted headless export keeps semantic Program hash
`b5ccc04d4b3302db3a4dfdc519371fb1e3feefb6d21c7a3e8d4a2f371dec5ed4`,
contains 10,400 function records and 5,720 bodies, and passes both export and
ABI gates. The deterministic declaration/translation-unit generator is now
implemented; see `docs/compile-readiness.md`.

### Q-045 Assemble the accepted corpus into a deterministic source tree

Status: implemented offline. `tools/st_source_tree.py` verifies the passed
receipt and exact manifest hash, renders exported datatype paths in dependency
order, declares referenced globals/imports, assigns every internal function the
stable free symbol `st::fn_ADDRESS`, carries external identities from
`call_relations.jsonl`, and atomically emits `src/ST.exe`.

The current tree contains all 5,720 bodies in 318 translation units. Embedded
and recovered debug evidence places 1,044 bodies under original paths; 4,676
remain in deterministic owner/address fallback units. The complete generated
header passes Clang C++17 syntax checking. Full object compilation is not yet a
success criterion: its diagnostics now form the next address-stable queue for
anonymous byte fields, pointer/scalar role conflicts, untyped vtable slots, and
weak prototypes. The generator never mutates Ghidra or fabricates image-backed
global definitions. See `docs/source-tree-generation.md`.

### Q-046 Establish an address-stable source compilation loop

Status: first layer implemented offline. `tools/st_compile_audit.py` verifies
the generated source manifest, compiles every translation unit independently,
and normalizes compiler diagnostics back to stable function addresses. Its
default output is ignored under `.st-local/`; no compiler path, run timestamp,
or machine-local diagnostic is added to the deterministic source tree.

`STSourceTreeGenerator` now retains only the exact unnamed-byte record views
which statically typed code actually names, including indexed/by-value receivers
and nested pointer-member chains. It also emits non-virtual C++ member wrappers
for exact receiver-aware primary-vtable slots. These wrappers preserve readable
`object->method()` spelling while forwarding through the explicit physical
vtable. Uniquely owned non-virtual `__thiscall` functions receive ordinary
forwarding class methods over `st::fn_ADDRESS`; they do not synthesize
inheritance or change packed layout.

The accepted corpus materializes 2,678 byte views, 780 physical-vtable wrappers,
and 1,292 ordinary source methods. It also resolves 247 exact address-taking
uses where an image object and a C++ record type share a name. A fixed Apple
Clang C++17 probe capped at 64 errors per translation unit passes 178 of 318
units and maps 2,196 of 2,213 retained errors to function addresses. The former
weak-call-boundary cluster is closed generically: call-argument mismatches fell
from 1,226 to zero and assignment mismatches from 1,426 to 72. The next queues
are undeclared identifiers, pointer indirection, non-callable values, and
invalid operands. Treat the cap as a comparison baseline, not a complete error
total.

### Q-041 Closed narrow returns and exact address/piece presentation

Status: implemented and accepted. Seven non-manual functions received a
machine-proven `byte`/`ushort` return after complete reverse callee CFG and
forward caller-use CFG audits. `LookupRecordByte` has 364 low-byte consumers,
one explicit result kill, and no full-width or unresolved caller path; its old
`CONCAT31` return is now an ordinary byte field return. The confirming ABI pass
emits zero proposals.

The same layer adds exact exporter folds for same-base low-piece composition,
runtime-stride typed DArray addresses, and interior addresses in generated
fixed-stride global record arrays. The accepted corpus contains 697 low-piece
helpers, 434 `DArrayAt<T>` address/index views, and 71 record-address views.
Compared with the retained pre-export baseline, dynamic-array debt fell by 242,
flattened-record debt by 56, packed-piece debt by 351, and raw pointer offsets
by 16. The export gate passes with no hard regression; four remaining warnings
are nonblocking stage-transition counts.

Local-lifetime type comparison now treats equivalent typedef/pointer spellings
as the same anchor family. Proposals fell from 605 to 458 and conflicts from
328 to 175, eliminating 152 `LPSTR`/`CHAR *`/`char *` alias conflicts without
weakening genuine signedness or value-domain conflicts.

### Q-042 Name source-family buffer descriptors without geometry merging

Status: implemented and accepted. `STTypeFamilyAnalyzer` now derives a generated
source family only from one hash-intact script-owned pointer shape, one
unambiguous recovered library-source basename, at least three exact
interprocedural flows into the first explicit parameter spanning two callees,
and at least two semantically named functions. Basename collisions, multiple
source shapes, incomplete flows, and geometry-only matches remain review-only.

The first family promotes `AnonShape_006B5B10_E0D06CF1` to
`RecoveredSourceFamily_dibcopy`: seven exact first-parameter flows reach six
destinations, including the named `DibPut` and `CPanelTy::PaintBRLife`
functions. `STTypeLifecycleApplier` performs the one exact global identity
replacement from the recorded source shape; it does not merge other equal
layouts. The broad anonymous-shape count falls from 4,829 to 4,151 without an
ABI change.

### Q-043 Refine generated members and exporter SSA presentation

Status: implemented and accepted. After recursive-node identity is independently
proven, exact direct scalar casts refine its `short` members at `+0x04/+0x06`
and `int` members at `+0x40/+0x44`. The global-record pass now scans every exact
record reference even when the compiler synthesized the stride, retains
hash-owned concrete fields monotonically, and requires matching typed stores
and consumers before replacing a four-byte scalar with `T *`. This recovered 11
`DArrayTy *` record members and converged to `unchanged=1`.

Exporter-only normalization splits closed integer lifetimes from pointer-typed
SSA names, removes unused `code *` declarations while retaining live unresolved
callbacks, folds an exact bulk-zero tail byte into `memset`, removes only a
type-proven redundant narrow-integer-to-double promotion, and fingerprints only
composite members actually rendered by a cached body. The pathing-grid product
is now an `int` lifetime, the recursive-node casts render as members, and
`LookupRecordByte` remains a direct byte field return. Live `code *` values and
the remaining closed-ABI narrow-return artifacts are deliberately not guessed.
Accepted export `63f884ee37f1...` reused all 10,392 function bodies, passed the
broad and ABI gates with zero errors/warnings, and retained zero failed bodies.

Generic field/data names are a later semantic-naming layer. They must not drive
layout or ABI changes merely because their raw occurrence counts are larger.

### Q-040 Bound adjacent jump and lookup tables

Status: implemented and runtime-confirmed. `004AE0B0` contains a four-entry dword jump
table at `004AED14..004AED23`, immediately followed by a byte lookup table at
`004AED24`. Ghidra reads the first lookup bytes `00 01 03 03` as a fifth
little-endian code pointer (`03030100`) and warns that it cannot read that
address. The executable bytes are intact; the recovery error is the inferred
table boundary.

`STJumpTableBoundaryAnalyzer/Applier` implements this as a general database
repair, not an address suppression. The machine scan found 407 bounded table
candidates across 235 functions, but only the one function whose fresh Ghidra
output reported jump-table truncation was automatic. Its two adjacent tables
received finite Ghidra switch overrides (two and four destinations); the other
405 rows remain disabled review evidence. A confirming fresh analysis reports
zero functions with the truncation warning, keeps both owned overrides enabled
for stale-baseline validation, and emits no `03030100` read warning.

### Q-047 Converge local lifetimes and legacy generated class layouts

Status: implemented, runtime-confirmed, and accepted. Ordinary symbol-less and
local-to-local nominal `typed_copy` values can no longer bootstrap their own
lifetime type. Exact typed parameters/globals/call boundaries remain valid
anchors; the one local exception is an exact pointer chain ending at the same
hash-intact recursive-node identity. Split merge groups receive deterministic
collision-free names and must reattach to the same machine anchor after a fresh
decompile. The mutation staircase applied 527, then seven, then zero rows. The
final broad pass reports 98 already-correct groups, 91 preserved reattachment
failures, three real conflicts, and no mutation.

Class-layout hashes are now computed from the installed `StructureDB`, after
Ghidra canonicalization. A legacy script-owned layout with a divergent
pre-install hash is not rebaselined or rebuilt: `repair_mode=surgical` permits
only exact marker-owned components which still match their recorded baseline,
preflights all target datatypes, preserves unrelated fields, and records a
separate overlay hash. This refined five `CPanelTy` and nine `HelpPanelTy`
fields; the confirming pass reports 110 unchanged applicable classes and zero
conflicts. Source-family pointer types are also protected from lateral
prototype refinement.

Accepted run:

- run `c70e28be14e413bb4affd6eeddf76d449477c66fd028c8cf9b7a7df932d0d615`;
- semantic hash `3e516e69565c493f8efc3b24ab81815cf4ab4dbbadeb020a73b9584e9721d2d6`;
- corpus manifest `c5ca336f0fa2d0488d8bd833b95629f8f4e7d4b7297a88c9398ef5d99e0e37bd`;
- 10,392 functions, 5,712 bodies, zero failed bodies, 2,729 typed vtable slots;
- export gate: zero hard regressions and three nonblocking warnings;
- full-pipeline duration: `01:07:19`;
- compiler audit at 64 diagnostics per TU: 69/318 pass, 4,762 errors, 4,757
  address-mapped; 828 fewer errors than the preceding 5,590-error baseline.

The latest compiler-driven layer closes two broad declaration causes without
adding image addresses or game-specific type lists. Exact exported datatype
paths now preserve global arrays and records in generated declarations, cutting
scalar-subscript diagnostics from 1,138 to 76 and missing-record-member
diagnostics to 43. `STGlobalDataAnalyzer` additionally recovered 77 narrow
character globals from exact bounded `REPNE SCASB` machine scans after an
earlier call-boundary quorum recovered 14 more; both analyzer/applier pairs now
converge with zero enabled rows. Source generation resolves address-coded
function leaves by entry address and removes 116 stale line-wrapped owner
qualifiers after rewriting them to `st::fn_ADDRESS`.

Latest accepted corpus state:

- semantic hash `b5ccc04d4b3302db3a4dfdc519371fb1e3feefb6d21c7a3e8d4a2f371dec5ed4`;
- manifest `6847961dcc13a9c6d104a63a7f88383ba13815fa70cd98c5267d4c4966029ce3`;
- accepted export run `51989204f2f3f306c556cf4ef551f67584b92210595ac8c502cc353529213d5b`;
- 10,400 functions, 5,720 bodies, zero failed bodies, 2,737 typed vtable slots;
- export and ABI gates: zero errors and zero warnings;
- fully warmed full-export duration: `00:21:24`, with all 10,400 bodies and all
  5,720 function-quality analyses reused.

The character scan now follows every forward CFG path from an exact EDI global
load to a common zero-AL `SCASB` tail. The first full pass applied 48 additional
character-storage facts, including switch cases which the old eight-instruction
linear window could not reach; the confirming analyzer has zero enabled rows.

The offline source layer closes four broad assembly causes without introducing
image-specific lists: 145 invalid address-coded global spellings, 78 external
address-taken labels, 17 calls uniquely resolved by exported arity, and 40
lexically closed exporter-tagged stack-slot lifetimes. `CONCAT`/subpiece/carry
runtime operations are inline templates rather than comma-sensitive macros.
The 64-error-per-TU compiler audit now passes 178/318 units and retains 2,213
errors, 2,196 address-mapped; no syntax diagnostic remains. The last malformed
`DArrayAt` was not papered over: the exporter detected its impossible arity,
freshly decompiled the body, and tightened alias recognition to standalone
assignment statements.

The call-boundary/lifetime pass reduced assignment diagnostics from 1,426 to 72
and call-argument diagnostics from 1,226 to zero without class-, method-, or
address-specific rules. The next largest compiler clusters are 888 undeclared
identifiers, 354 pointer-indirection errors, 261 non-callable values, and 146
invalid operands. Mixed pointer/scalar merge groups, declaration identity, and
the 1,888 raw indirect calls must be repaired from machine/call-boundary
evidence rather than hidden behind generated casts.

The analyzer cache now covers 24 expensive read-only nodes using their script,
semantic Program, dependency, and artifact fingerprints. A fully warmed no-op
run leaves `Program changed=false`; appliers remain authoritative and all final
fixed-point, evidence, ABI, and export gates still execute. Do not extend the
cache to a new analyzer unless its exact semantic dependencies and complete
output set are declared.

### Q-048 Recover output lifetimes, non-switch states, and exact grid division

Status: implemented, runtime-confirmed, and accepted. Full-width generated
scalar fields now survive contained low-word views; complete narrow partitions
retain their existing higher-priority proof. Prototype propagation recognizes
the post-call value of an incoming stack slot only after a complete definite
out-parameter write, and exact trusted pointer-producing EAX paths may repair a
generic return boundary. Comparison-only class-state fields include bounded
load/compare and `DEC/SUB` equality chains plus exact register constants.

`STRubbishC::GetMessage` now uses direct signed `int` members at `0x1D5/1D9/1DD`,
a three-value enum at `0x1FA`, a `uint` saved-data length, and a `byte *` result
from `0062F940`. Its full coordinate conversions render through
`STBiasedDiv16`. Across the corpus the exact two-branch normalizer reduced the
raw `0x28c1979`/`0x51eb851f` family from 511 to 219 occurrences and emits 369
helper calls. Remaining alias-mismatched and split-result forms are the next
SSA-lifetime presentation queue; unrelated negative-multiplier scale
calculations are explicitly excluded.

Accepted state: semantic hash
`76982f60fdd65a328a929e0995e61dde20d94ba44feead0fd812518e0c55c32d`, corpus
manifest `f3e435c54509e60165fb935a02a57084895dddc7b0c68cc550adfdd7fa7ee26c`;
10,400 functions, 5,720 bodies, zero failed bodies, 2,737 typed vtable slots,
and zero export/ABI warnings or errors.

### Q-049 Recover source-bracketed static library helpers

Status: implemented, runtime-confirmed, and accepted. A raw four-argument
function-table call in `0075FA00` initially appeared to be an untyped C++
vtable call. Machine argument setup and the surrounding `jquant1.c` anchors
instead identify the function as a missed static IJG JPEG helper; its slot is
an ordinary memory-manager callback, not a `__thiscall` virtual method.

`STLibraryAnalyzer` now classifies a static helper only between its nearest
exact source anchors when both anchors name the same normalized compilation
unit, the helper has a direct caller, and every direct caller remains inside
that closed interval or is independently classified as the same library. This
recovered 96 linked-library helpers without conflicts, including five helpers
inside the `jquant1.c` interval. It does not perform unrestricted call-graph
closure and therefore does not consume indirect application callbacks.

Accepted state: run
`3af397a8ad99b62a8119ee85de446470e1ef4cce6dc1d2f18fccdcd589d8f980`,
semantic hash `b5781d678f5958c4addf367f089811c7953a2eaaaaa43d6b5cdad943f81cac67`,
manifest `9ae4850a02520eb5eb8c2e91af12effda2495f49e69a1916f37c0416407adaa2`;
10,400 functions, 5,624 game-owned bodies, zero failed bodies, and 2,737 typed
vtable slots. The export gate accepted all 96 explicit library exclusions with
zero hard regressions; its four warnings are improving stage transitions. The
ABI gate reports zero errors and warnings.

### Q-050 Recover fixed and dynamic stack-storage semantics

Status: implemented, runtime-confirmed, and accepted. The canonical VC6 x86
stack probe is now discovered from its complete machine body rather than an
image address or old symbol. `STUtilityFunctionApplier` attaches Ghidra's
built-in `alloca_probe` call-fixup, so callers are decompiled with a dynamic ESP
adjustment instead of treating the helper as an ordinary zero-argument call.
The semantic Program ledger and address-stable caller fingerprints include the
non-empty fixup, while absent fixups remain sparse and do not invalidate the
rest of the corpus.

`STStackObjectAnalyzer/Applier` separately classifies exact fixed
EBP-relative `REP STOS` spans and dynamic probe sites. The accepted scan found
249 fixed zero spans and 105 dynamic-allocation sites across 5,624 game-owned
bodies. Of the fixed spans, 232 intersect another Listing local: Ghidra cannot
represent both lexical lifetimes over the same physical stack bytes, so these
remain review/presentation evidence rather than destructive variable
replacement. Eight raw fixed roots now render as deterministic
`stack_bytes_neg_OFFSET[N]` byte-storage objects. Residual raw-stack references
remain in 95 functions and are kept distinct as dynamic allocation, SEH,
slot-reuse, or not-yet-classified debt.

Concrete machine examples establish the boundary. `006971B0` computes
`field_583B * 4`, calls the recovered stack probe, stores the resulting ESP, and
indexes the allocation in four-byte units; Ghidra now emits the
`alloca_probe` injection but still reports that it cannot fully track the
dynamic spacebase. `005D1400` reserves a fixed frame and zeroes exactly
`0x451` bytes at EBP-relative `-0x67c` (Ghidra stack offset `-0x680`), while a
later lexical local begins 0x40 bytes inside that span. `006D63E0` uses a raw
slot as compiler SEH/saved-stack bookkeeping and is deliberately not promoted
to an ordinary source array.

Accepted state: run
`7e8d052cb16c9d3925800a76e4d63e96dd362b1478285fb2b4a1d0570a564daa`,
semantic hash `cf7c5c8b081950dd4d95667fcf9e953005336dea1034ffd5ef7ee7addc89db12`,
manifest `af110f689c9bdfe2ab4a221a87b7d6da60ce4076f792ac2f3e0f5dcf01619a9c`;
10,400 functions, 5,624 bodies, zero failed bodies, and 3,192 typed vtable
slots. The corrective export reused 10,398/10,400 bodies, passed both gates
with zero errors/warnings, and took `00:04:50`. The regenerated 64-error-per-TU
compiler audit passes 185/321 units with 1,598 errors, 1,581 address-mapped—47
fewer errors and two additional passing units than the preceding 1,645-error
baseline. A subsequent unchanged export reused 10,400/10,400 bodies and
5,624/5,624 quality analyses, left `Program changed=false`, and completed in
`00:01:56`.

### Q-051 Recover pointer-valued globals and singleton publication

Status: implemented, runtime-confirmed, and accepted. `STGlobalDataAnalyzer`
now proves a neutral pointer role without guessing a pointee when one exact
global value is dereferenced at least three times across two functions, or is
used as the receiver at least three times across two callers and two distinct
`__thiscall` callees. A concrete class pointer still needs independent evidence:
either all-predecessor CFG propagation of an unadjusted named method receiver
through exact register/EBP-stack copies into the global store, or a trusted
concrete-pointer function whose every RET returns that exact global or null.
Calls kill volatile receiver facts and CFG joins intersect them.

The accepted pass typed 19 global words, including 14 deliberately neutral
`void *` values and five concrete singletons: `TLOFakeTy`, `HelpStringTy`,
`SoundManagerTy`, `SndUnderAttMenegC`, and `AiBossClassTy`. The newly typed
singletons recovered 29 structural methods, one propagated prototype, eight
`SndUnderAttMenegC` DArray specializations, and one exact local-lifetime split.
The generated-type lifecycle then removed 1,014 unreferenced generated types.

Accepted state:

- run `6820bd712a048ce4e5b0294d740fe3c82bafdf4079d4384a80029686c1fe637f`;
- semantic hash `1f669587552e8e1c36194655261ec8115e211916c56b2db8bdcfc4d78e15cd67`;
- corpus manifest `0c74fa4297a743f7e423b089334381efd2f5051b4502b55046916c896d19036f`;
- 10,407 function records, 5,555 bodies, zero failed bodies, and 3,192 typed
  physical-vtable slots;
- export gate: zero hard regressions and six non-blocking warnings; ABI gate:
  zero errors and warnings;
- raw indirect calls decreased by 38, raw pointer offsets by 50, undefined
  occurrences by 176, and generic data symbols by 170;
- regenerated source contains 5,555 bodies in 322 translation units and 13,398
  audit rows; the fixed 64-error Apple Clang audit passes 193 units and retains
  1,435 errors, 1,418 mapped to stable function addresses.

### Q-052 Recover use-site pointer roles and callable table slots

Status: implemented, runtime-confirmed, and accepted. The new
`STIndirectCallsiteAnalyzer/Applier` attaches an address-stable Ghidra call
override only from exact physical dispatch consensus or a complete machine
fallback. The fallback derives argument count from pushes/cleanup, receiver
role from the table-load chain, and only neutral machine-width parameter/return
types. It never widens the shared vtable member. A script-owned stale override
is removed when the evidence disappears.

The first broad attempt exposed an important negative boundary: 195 machine-only
overrides in one huge function increased unresolved register inputs by 13.
Machine fallbacks are now capped at 32 per function; crossing that density
suppresses the entire fallback family while retaining exact physical-dispatch
rows. The accepted fixed point contains 145 enabled callsite overrides from
3,431 machine candidates, all unchanged on the confirming pass, and preserves
3,192 typed physical-vtable slots. Source generation turns 121 exact duplicated-
receiver sites into readable member calls through 26 non-virtual forwarding
wrappers and fails hard if that spelling regresses to a nested
`exact_indirect_callee` expression.

The same accepted layer extends generated global pointer roles from exact
pointer-producing stores plus repeated dereferences, isolates exact byte-pointer
addition lifetimes, prevents the legacy PointerShape pass from downgrading
modern contextual/source-family records, and splits 260 safely bounded reused
parameter lifetimes across 183 exported functions. Exact `REP STOSD` byte-pointer loops,
packed-bit access, signed division by four, and 16.16 rounding are presentation
normalizations only.

Accepted state:

- run `036d42eb0e484bbb8e66c58b122cf717ed21ee49f3a6115be79be02c267db8b5`;
- semantic hash `f5a831a90f31a838d0544d14c8d8bb95976a1aecae7346b11867562ab0027971`;
- corpus manifest `4cfa3a9f97a05ffcef736e9e0653fbf0531c142fe45eda7af6b3775cc211ab73`;
- `pseudocode_runtime.h` hash
  `e862abf02069a82b42314c50a439d81f7c9b31529c2ec493c0590f99e8e9196d`
  is bound by that manifest;
- 10,407 function records, 5,555 bodies, zero failed bodies, and export/ABI
  gates with zero errors and zero warnings;
- quality inventory: 1,722 raw indirect calls, 2,027 raw pointer offsets,
  17,609 undefined occurrences, 476 residual stack-slot-reuse occurrences, and
  407 unresolved register inputs;
- generated source contains 5,555 bodies in 322 translation units and 13,479
  audit rows. The fixed 64-error Apple Clang audit passes 203 units and retains
  1,109 errors, 1,092 mapped to stable function addresses.

### Q-053 Recover mutable byte-buffer parameters and pointer-to-byte bit writes

Status: implemented, runtime-confirmed, and accepted. `STPrototypeAnalyzer`
now refines a generic pointer parameter to `byte *` only after complete local
machine def-use proves byte-only reads and writes, permits exact `REP MOVS`
transport, rejects every wide dereference/escape, and observes at least two
exact direct callsites. The proof does not specialize heterogeneous loader
buffers or infer an array extent from the pointee.

The current scan audits 694 candidate parameter boundaries and is at a fixed
point with no new automatic rows. The representative `0040F4D0` boundary is now
`byte *`: four exact callers, three byte reads, six byte writes, one bulk-copy
transport, no wide dereference, and no escape. Packed bit set/clear spelling
remains an exporter presentation rule after pointer identity is independently
established.

### Q-054 Recover count-driven scalar stack output arrays

Status: implemented, runtime-confirmed, and accepted. The new
`STStackOutputArrayAnalyzer/Applier` identifies the final scalar-pointer
parameter of an ordinary non-varargs callee, reconstructs the exact
EBP-relative caller root, requires at least two exact output calls, and then
requires at least two consumers which test the returned count, walk the root by
the scalar width, and decrement the saved count. Capacity is bounded by
contiguous generic Listing storage up to the next distinct stack local; manual,
imported, stale, and overlapping semantic locals are preserved.

The broad scan found 712 scalar-output calls and 440 candidate stack roots.
Only one met the complete automatic proof: `AiEventClassTy::GetMessage` now has
`uint output_values_neg_34[8]` instead of a false local `DArrayTy` assembled by
High SSA. It is supported by 101 exact output callsites and 69 independent
count-driven consumer loops. The confirming pass reports `unchanged=1`; the
other 439 rows remain review-only (381 lack two exact calls and 58 lack two
complete consumers).

The exporter and source generator now enforce complementary readability gates.
Corpus casted-call results are canonicalized across line wrapping and
`ST_CALLSITE` comments before address-stable comparison. Generated source is
built in staging and compared per address for raw indirect calls, duplicated
receivers, generic pointer towers/declarations, stale member calls, malformed
qualified address symbols, and pointer-boundary casts before atomic promotion.
The export gate additionally requires zero standalone hard-text blockers, so a
runtime helper without its local compatibility include cannot be accepted.

Accepted state:

- run `0f7cf44df4071e1b63ca594a65fd321b4a018f97fc18d659ec156682961f1ba3`;
- semantic hash `5b9cb0ca21c5a22ae7bdc6449926c6635a71c962d8cba660e88412e981f25f6b`;
- corpus manifest `d2fdb70aff3d23363b3bbe1c3c03a0bcbdff5b075b356d0e00b3fb7d1b853006`;
- 10,407 function records, 5,555 bodies, zero failed bodies, 3,192 typed
  physical-vtable slots, zero export warnings/errors, and zero ABI warnings/errors;
- 1,452 canonical casted-call-result expressions form the new address-stable
  baseline; the old line-sensitive count remains diagnostic only;
- the fixed 64-error Apple Clang audit passes 243/322 translation units and
  retains 505 errors, 488 mapped to stable function addresses.

### Q-055 Close residual raw-vtable callable and pointer/word clusters

Status: implemented, runtime-confirmed, and accepted. The indirect-callsite
analyzer now applies its 32-override density guard to the fallback rows which
remain after same-pass physical-slot promotion. A uniquely owned raw physical
slot can use one dense-function consensus only after at least eight exact
unadjusted calls agree on one arity and return role; the corresponding per-call
fallbacks are removed from the same proposal.

For `AnonReceiver_0064A970VTable`, twenty exact two-word calls therefore recover
one physical `slot_20`, while seven sparse calls retain address-stable ABI views
for slots `10`, `14`, `1C`, `24`, `28`, and `2C`. The first apply changed eight
targets; the confirming pass reports `applied=0`, `unchanged=288`, with no
preserved rows or conflicts. No ST address, class name, or slot allow-list is
embedded in the heuristic.

The source generator also makes pointer-to-neutral-word transport explicit at
an exact recovered member-call boundary through `machine_word_boundary_cast`.
This is ABI presentation only and is recorded as
`exact_indirect_argument_boundary`; it does not specialize the recovered
parameter type.

Accepted state:

- run `b5d378b5465f4c62fc65ef612e22ea35ff7ce3bf21ebbb840586444d2bc9a587`;
- semantic hash `bfd44643f2e5256a9d5836adcbb3b547e17dbf6a8d41f24358ff514c2e258237`;
- corpus manifest `79df375cf2f9f1a65879b306993696c6d6ec1334af4404cf1b98a684145283cc`;
- export and ABI regression gates both pass with zero errors and warnings;
- all 82 focused generator tests pass;
- the fixed 64-error Apple Clang audit passes 244/322 TUs with 450 errors,
  436 address-mapped;
- calls through `void`, dereferences of `void *`, and compiler diagnostics in
  the `006D8A60` pointer/scalar family are each zero.

### Q-056 Ratchet source compilation and close wrapper/declaration failures

Status: completed for the source-assembly boundary.

Establish a deterministic address-stable compiler regression ratchet over the
existing ignored Apple Clang audit. Compare only the same C++17/MS-extension,
ILP32, 64-errors-per-TU configuration and the exact accepted source manifest.
Raw compiler output stays under `.st-local/`; the durable policy must contain no
machine path or wall-clock timestamp. A source-generation candidate is rejected
when a previously passing TU fails, a per-address diagnostic family increases,
an unaddressed error appears, or one TU newly reaches the diagnostic cap.

The first concrete family is generic, not an address patch. A physical vtable
slot may be conservatively variadic while the generated convenience member
wrapper is currently emitted from one zero-argument view. In `0066ACC0` this
produces 63 calls with one argument to `slot_00()`, accounting for most of the
76 current arity errors. Generate exact forwarding overloads or use-site member
wrappers from the already exported callsite ABI families; never narrow or widen
the physical slot merely to satisfy C++ overload resolution.

Close the remaining source-boundary failures in the same item:

- undeclared p-code/decompiler tokens such as `puRam00000000`, `register0x*`,
  `pARam*`, `unique*`, and stale switch labels must become explicit recovery
  rows or hard presentation blockers rather than leaking into generated C++;
- namespace/import/declaration identity must be resolved from exported records,
  including address-taken functions and host ABI records;
- declarations may be hoisted across `goto`/`case` only after exact lexical
  dominance and initialization checks;
- `STMessageArg` source facets may expose only the exact scalar/pointer union
  view already present at that message boundary.

Completion criteria:

- no translation unit reaches the 64-error cap;
- zero unaddressed compiler errors;
- zero generator-owned member-wrapper arity, missing declaration, stale token,
  or lexical-lifetime diagnostics;
- source readability remains per-address nonincreasing and all focused generator
  tests pass before atomic promotion.

Implemented result:

- `tools/st_compile_audit.py` emits a deterministic address-stable snapshot and
  compares the pinned compiler/configuration, every TU pass/cap state,
  `(function address, diagnostic family)` counts, and stable unaddressed
  families. A capped baseline TU is treated as a truncated prefix rather than
  false proof that its unseen families were absent;
- `config/source-compile-regression-baseline.json` is updated only by the
  explicit reviewed `--update-baseline` path. The Docker frontend exposes
  `compile-audit-baseline`; a failed gate cannot update it;
- variadic physical vtable members preserve their fixed ABI prefix and forward
  the remaining use-site arguments through a template pack. Fixed physical
  member arguments receive exact pointer/word boundaries without changing the
  Program ABI;
- exact address-valued functions, stale qualified globals, missing exact
  address-coded global declarations, CPUID p-code spellings, opaque High
  storage, narrow promoted incoming slots, scalar output slots, and exact
  `STMessageArg` facets are assembled generically from exported identity/type
  records;
- the declaration detector no longer mistakes a preceding `LAB_*:` label for
  a C++ type. Unsafe goto/case lifetimes are hoisted only when their machine
  storage width or incoming integer promotion is independently exact;
- pointer-typed reused SSA coordinates are converted at the `STGridAt3D`
  machine-word boundary, so template diagnostics retain a function address.

Accepted source-only state:

- source manifest
  `374b34119f6743afee551b66365df444ee0f876d0f131380f41ff9a31f9fe0b2`;
- tracked baseline SHA-256
  `b9f8e86f012dd4278f826d2eb491d56cd312881c9635b0e81f6d87b417dcb3ca`;
- pinned Docker Clang audit: 258/322 translation units pass, 329 errors remain,
  all 329 mapped to stable function addresses, no TU reaches the 64-error cap,
  and the regression gate passes with zero regressions;
- zero compiler `undeclared_identifier` diagnostics and zero unaddressed
  diagnostics. The former 63-call variadic-wrapper arity family is gone; the
  remaining 11 arity diagnostics belong to ten explicit address-stable ABI
  review sites;
- 103 focused Python tests pass, `bash -n` passes for the Docker frontend, and
  the atomic per-address readability gate passes.

### Q-057 Separate value-domain lifetimes and close return ABI contradictions

Status: complete as an independent acceptance layer. Q-058 and Q-059 are also
complete, but neither the successful Q-059 aggregate pass nor its zero-error
C++ compile was used as evidence that Q-057 was closed.

Use normalized compiler diagnostics only as an address-stable discovery queue.
For every enabled repair, re-prove the machine/p-code anchor in Ghidra. Extend
local-lifetime recovery to distinguish pointer, scalar, floating, DArray,
stack-output, and post-call values which share one Listing local or stack slot.
A whole-local type is forbidden when the domains are not one persistent High
Variable; use a dominance-safe exporter lifetime only when Ghidra cannot
represent the split.

Initial representative families are:

- `0064A970`: callback results currently merge `int *`, `byte *`, and floating
  values;
- `00548C40`: an output pointer and later x87/float value share storage;
- `00605B60`: a scalar switch domain is rendered as `undefined1 *`;
- `00652810`: DArray, scalar, pointer, and count-driven output lifetimes still
  collide after the recovered fixed output array;
- functions whose current `void` return is consumed as a scalar or pointer.

Return refinement continues to require complete callee return-path evidence and
complete caller consumption. String-like `char *` and binary `byte *` parameters
must be distinguished from full def-use and unanimous call-boundary consumers;
the C++ compiler's signed-char rules are not semantic evidence.

Completion criteria:

- the final source tree contains no machine-proven pointer-to-float,
  float-to-pointer, pointer-as-scalar/switch, void-value consumption,
  integer/EAX-versus-x87 return, wrong-width EAX/AX/AL return, incoming-parameter
  retyping, or merged pointer/scalar/DArray/output-buffer/post-call lifetime
  contradiction;
- a dedicated address-stable Q-057 closure audit checks the live Ghidra Program,
  machine/p-code anchors, call boundaries, and generated C++. Each row records
  function, storage/local/parameter, conflicting value domains, definitions and
  consumers, the selected repair or exact rejection reason, and one of
  `resolved`, `neutralized`, `review`, or `conflict`;
- compiler diagnostics are discovery input only. Every Program mutation is
  supported by instruction/p-code, calling convention, storage, and complete
  required caller/callee coverage;
- distinct machine lifetimes are split by `STLocalLifetimeAnalyzer/Applier`
  only at a stable anchor. An exporter-only lifetime is allowed only with exact
  dominance, no crossing label, and no stable Ghidra representation. One late
  use never licenses whole-local typing;
- an unknown semantic type remains neutral machine-word storage with exact
  per-use views. Neutralization is acceptable; an invented pointer, scalar,
  class, or container type is not;
- return ABI changes retain the existing all-reachable-return-path,
  accumulator/x87-definition, and complete caller-consumption requirements and
  must pass the ABI regression gate without recursive proof through generic
  signatures;
- representative families `0064A970`, `00548C40`, `00605B60`, `00652810`, all
  current void-value consumers, and all compiler pointer-indirection/return
  diagnostics caused by merged lifetimes or return ABI are resolved or honestly
  neutralized;
- arbitrary generator casts, address allow-lists, whole-local retyping,
  compiler-driven prototype edits, zero/stub substitutions, deletion of the
  expression, and bare `USER_DEFINED` provenance cannot close a row;
- the only permitted residue is machine-correct neutral storage, an explicit
  review-only conflict with no safe automatic action, or an honest unresolved
  register/SEH live-in which has no false type and no contradictory source
  lifetime;
- the closure audit has no unresolved machine-proven contradiction, all safe
  proposals are exhausted, a confirming pass changes nothing, the final
  manifest compiles without Q-057 diagnostic families, and ABI, export,
  readability, and compiler gates pass without source casts masking a lifetime
  or return problem.

Accepted Q-057 result:

- `STValueDomainClosureAnalyzer` records 1,854 current machine-domain rows;
  1,757 retain their exact p-code anchor, 1,176 retain an exact call boundary,
  and none is a machine-evidence conflict;
- the joined closure contains 2,154 address-stable rows: 239 `resolved`, 547
  `neutralized`, 1,368 honest `review` rows, and zero `conflict`. Review rows
  preserve machine-correct neutral storage or ambiguous same-domain semantics;
  they are not unresolved machine-proven source contradictions;
- all 107 automatically applicable local-lifetime proposals are already at
  confirming `unchanged` state. The return-semantics pass has 97 review rows
  and zero automatically applicable proposal;
- source-only closure is limited to 244 complete exact CALL-operand families,
  28 incoming-parameter-slot lifetimes, 14 pointer/float storage views, nine
  output/post-call lifetimes, four pointer/switch views, and one phantom
  `void` assignment. The source audit joins every CALL view by function,
  p-code sequence anchor, resolved target, and operand; function-address
  coincidence alone cannot close a row;
- `00548C40` is neutralized by exact per-use boundaries, `00605B60` has the
  persistent scalar lifetime, `0064A970` is neutralized by exact machine call
  views, and `00652810` has six neutralized rows plus eleven explicit
  machine-correct review rows with no false shared source lifetime;
- the accepted Program semantic hash is
  `03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`,
  the corpus manifest is
  `f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`,
  and the generated source manifest is
  `61783544f94bb833e902b34ef2b5c96d347db93e1dc34903319993af01ab6bdb`;
- all 328 translation units compile independently with zero errors and zero
  warnings. ABI, export, per-address readability, compiler regression, Q-057,
  revalidated Q-059, and deterministic snapshot round-trip gates pass.

### Q-058 Recover callable ownership and indirect-call families

Status: completed. The first CFG-aware polymorphic-receiver layer is accepted
locally: reaching-definition analysis now follows convergent predecessors and
callee-saved receiver transport instead of stopping at conditional branches.
It recovered 54 exact slot-`0x2c` dispatches in the paired object registration
functions without changing their neutral Listing parameter ABI. Export renders
those address-stable callsite proofs as `STGameObjC::vfunc_2C` member calls and
uses the same unanimous physical-base view for exact same-width fixed members.

The same pass recovered the sentinel-varargs 128-bit set builder from its
machine loop and 42 four-word global registries through closed copy/bitwise
dataflow. All 42 are `uint[4]` aggregates, including formerly undefined-memory
symbols, and exact word membership tests render through an element-width-aware
`STBitTest`. No image address, game type, or semantic-name allow-list is used.
The accepted corpus moved raw indirect calls from 1,509 to 1,455 and generic
data symbols from 14,452 to 14,210; the ABI and export gates pass. The next
Q-058 pass partitioned the remaining callsites by physical slot, stored
callback, callback parameter, function table, COM/external interface, linked
library runtime, and unresolved receiver provenance.

The accepted callable-receiver pass audited 95 dense parameter-origin groups
and installed the sole complete persistent structural family: 41 exact calls
through one slot in `00493D10`. Six storage-reuse families, three unresolved
callee-saved argument families, and all incomplete or ABI-conflicting groups
remain review-only. A separate address-local common-base proof recovered 35
calls in `STGameObjC::FUN_004845e0` across primary slots `0x2c`, `0x7c`, and
`0xbc` without persistently changing the neutral parameter. Derived extension
slots remain raw until their physical owner is independently known.

The callback-field machine audit now records 43 exact function-address stores
and ten generated-field candidates. None currently completes the full stored
target, trusted ABI, same-member indirect-call chain, so all ten correctly stay
disabled instead of manufacturing callback types.

The next accepted Q-058 slice fixed two missing evidence bridges. Callable
partitioning now recognizes `LIBRARY`/`LIBRARY_*` Function tags instead of
depending on a `Library::` namespace spelling, reclassifying 142 tagged runtime
sites without mutating their ABI. More importantly, exact parameter flow from a
hash-intact generated partial structure may now select one unique physical base
for address-local dispatch when every component is an exact offset/width prefix
and every slot ABI agrees. This recovered 14 calls in `00435B90` across
`STSprGameObjC` slots `0x2c` and `0xec` while leaving the reused `int *`
transport parameter untouched. A confirming pass applied nothing further.

The accepted corpus now has 1,318 raw indirect calls, preserves all 3,192 typed
physical slots, and passes ABI/export gates with zero errors or warnings. The
generated source audit passes 280 of 334 translation units and retains 192
compiler errors. The next Q-058 slice should recover exact typed-producer,
out-parameter, and container-element receiver identities without imposing
whole-local types on mixed SSA, reused storage, or neutral `DArrayTy` ABIs.

Partition the remaining raw indirect calls into physical vtables, stored
callbacks, callback parameters, ordinary function tables, external/COM-style
interfaces, and linked-library runtime code. Reuse the existing exact store,
load, receiver, stack cleanup, return-consumption, source-bracketing, and target
family evidence; a raw call or equal table geometry alone is insufficient.

Recover ownerless `__thiscall` functions only from independent caller-family
propagation plus unique physical-vtable agreement and sufficient receiver
extent. Do not infer class ownership from a semantic-looking name, one caller,
or source adjacency. Shared physical slot consensus outranks per-call overrides;
use-site overrides remain an address-stable last-resort ABI view and must be
removed when the physical slot becomes independently proven.

Completion targets, used as direction rather than permission to weaken proof:

- reduce the current 1,318 raw indirect calls to below 500;
- reduce ownerless `__thiscall` functions from 950 to below 400;
- reduce canonical casted call results by at least half;
- preserve every manual/imported ABI, all 3,192 accepted typed physical slots,
  and the per-function readability baseline.

The final accepted Q-058 checkpoint satisfies those targets without weakening
the evidence policy. The body corpus contains 459 raw indirect calls, 305
ownerless `__thiscall` functions, and 311 canonical casted call results, down
from the recorded 1,318, 950, and 1,383 reference counts. All 3,192 physical
vtable slots remain typed. Exact call-result views, physical/member receiver
views, callback and callable-local families, DArray element receivers, linked
library boundaries, and source-generation call boundaries are address-stable;
dense or conflicting fallbacks remain explicit review rows. The accepted
Program fingerprint is
`a7939e1e5340f76bc779b9617a409135d5be18cfcac6d040fa320fc1bf495d99`
and the corpus manifest is
`c6e099a7a23a3f36508cd7463210d095031021f1d8ac92822f6fb772ca1598db`.
Export, ABI, readability, snapshot round-trip, and compiler-regression gates
pass. The generated source audit passes 312 of 328 translation units with 35
addressed residual errors and zero regressions. A confirming pass has no
additional Q-058 application work; the remaining callable sites have explicit
rejection evidence and move forward as Q-059 or later semantic debt.

### Q-059 Consolidate aggregates, executable coverage, and semantic identities

Status: complete; Q-058 is complete and Q-057 remains a separate acceptance
layer.

After ABI and ownership stabilize, consolidate exact pointer layouts and
anonymous records through cross-function flow, complete copy/zero spans,
discriminator-local union facets, array stride/bounds, allocation roots, and
global producer/consumer evidence. Treat DArray runtime stride, packed transport,
and adjacent global storage according to their existing safety boundaries.
Geometry or a matching source basename alone must never merge identities.

Then classify remaining `DAT`/`PTR`/`UNK` objects as scalar, string, pointer,
array, table, or record before attempting semantic names. Recover additional
function boundaries from the 83,886 current meaningful unclaimed executable
bytes only when control flow, references, prologue/epilogue, or SEH funclet
evidence agrees. Control-flow restructuring and semantic field/function naming
are the final presentation layer; optimized shared tails and genuinely unknown
names may remain explicit review debt.

Acceptance criteria and work order:

1. Every translation unit in the final accepted manifest compiles independently
   with zero errors. The current 328-TU count is descriptive, not fixed; linking
   and image-backed runtime definitions remain a later milestone.
2. No raw pointer offset or anonymous shape may block compilation, violate the
   ABI, or require an unproved public type.
3. All automatically provable aggregate/layout candidates are exhausted. A
   confirming analyzer pass must propose no further safe application.
4. Every residual raw pointer offset is classified by stable function/address
   and exact reason: proven field not yet applied, packed/unaligned or union
   view, intentional byte cursor, dynamic DArray/runtime stride, array/pointer
   walk, or insufficient independent evidence.
5. Every residual anonymous shape records owner/provenance and the reason a
   merge is rejected. No pair which satisfies the current strict identity and
   compatibility rules may remain separate.
6. Geometry, source basename, image address, and metric reduction are never type
   or merge evidence. Manual/imported/`USER_DEFINED` protection, ABI/readability
   gates, and per-address nonincreasing policy remain mandatory; no address
   allow-list, hand-authored game type, arbitrary cast, or stub is permitted.
7. Every residual generic name, ambiguous layout, and meaningful unclaimed
   executable range is present in a complete address-stable review queue with an
   explicit rejection reason.
8. Q-057 lifetime/return contradictions which cause a compiler blocker are
   closed through the separate Q-057 evidence policy, never hidden by a
   source-generator cast.
9. After the last change, run a confirming no-change pass, ABI/export/readability
   gates, source generation, the full zero-error compile audit, snapshot creation
   and verification, and only then mark Q-059 complete.

The historical `<500` raw-pointer-offset and `<1000` anonymous-shape figures are
progress indicators only. Record the final achieved counts, but never tune the
corpus or weaken evidence policy to cross them. Work priority is: close current
compiler errors; recover the largest proven aggregate/layout clusters; exhaust
safe raw-offset and anonymous-shape proposals; then materialize the complete
review queues for the legitimate or unprovable residue.

Accepted Q-059 result:

- all 328 translation units in the final manifest compile independently with
  zero errors, and the compiler regression gate passes;
- the confirming full recovery pass has zero aggregate/layout mutations and no
  enabled safe pointer-shape or type-family proposal;
- 1,103 residual raw pointer offsets are fully classified by stable address:
  334 array/pointer walks, 21 dynamic DArray/runtime strides, 165 intentional
  byte cursors, 218 packed/unaligned or union views, and 365 sites without
  sufficient independent evidence. None blocks compilation or ABI recovery;
- 1,337 residual anonymous-shape occurrences have owner/provenance and explicit
  rejection evidence; the closure audit finds zero remaining safe merge pair;
- 123,594 residual generic identities and 1,843 meaningful unclaimed ranges
  (67,361 bytes) are present in complete review queues rather than being hidden
  behind invented names or types;
- the accepted Program fingerprint is
  `0c968ea8b4bda3df00f8692b19201788db1b245d22c1256efa238b38287c927c`,
  the corpus manifest is
  `37981da755a051f0da39ba7ef9c9da083f498265c27540a9bb8bc9dc64981c2b`,
  and the generated source manifest is
  `66671e3355a0513cdfad1e9c38576169725de4cf6ada0b5756dfc3176862d039`;
- export, ABI, per-address readability, Q-059 closure, snapshot round-trip, and
  compiler regression gates pass. The canonical packed snapshot is the verified
  deterministic image of that same semantic Program.

### Q-060 Inventory the post-recovery linker surface and startup closure

Status: complete as the bounded implementation of roadmap steps 5–6. Q-057,
Q-058 and Q-059 remain accepted; no Program, corpus or source-tree change was
made. Program/corpus/source identities remain those of the accepted Q-057
result above.

`STLinkSurfaceAnalyzer` supplies read-only machine references and original
PE-entry/TLS/IAT evidence; `tools/st_link_surface.py` binds that evidence to the
passed export and source manifests. `docker/run.sh link-surface` publishes the
deterministic inventory under `recovery/ST.exe/link_surface/` and keeps objects
and raw runner logs under ignored `.st-local/`.

Accepted result:

- 123,645 function/external/image-storage identities have categories and
  reasons; every entry-included identity has a deterministic predecessor path;
- 2,942 nodes are reached from the PE entry through recorded machine edges,
  increasing to 2,948 with generated-source requirements. This includes 558
  game bodies, 282 thunks, 427 excluded library bodies (250 MSVCRT and 177
  others), and 161 external imports;
- all 50 `LIBRARY_*` families retain their classification. Each lists included
  addresses and outward dependencies; 1,119 excluded library bodies have no
  recorded startup path and are **not** declared dead;
- original PE imports total 283 across 16 DLLs. The former 248/15 export count
  omitted 35 functions in nested `FSGS.DLL::CFsgsConnection` namespaces. The
  independent linker audit captures them without rewriting the accepted corpus;
- the closure retains 481 computed-flow, three dynamic resource/import, 23
  unclaimed executable-target and four unmapped-reference frontiers. It is a
  complete fixed point of recorded edges, not a proof of complete runtime target
  discovery. Proven-unreachable count is zero;
- the ELF32 discovery probe emits 328/328 objects, zero errors, and records
  6,258 remaining symbols after resolving 534 of the 6,792 undefined spellings
  against other emitted objects. This is neither a Windows link nor the minimal
  startup linker set; every symbol has an image/provider category or an explicit
  compiler-support contract;
- 1,477 warning-visible object diagnostics are retained by address. The older
  syntax audit filtered warnings. No diagnostic was used to infer a new type,
  weaken an ABI gate, or reopen Q-057–Q-059;
- deterministic regeneration, binding/tamper/closure-witness tests, full Python
  tests, Java compilation and unchanged accepted input hashes pass.

The next bounded audit was completed as Q-061 below. See
`docs/linker-surface.md` for the inventory contract.

### Q-061 Isolate library selection and quarantine unproved protected evidence

Status: complete as the **read-only audit layer** of roadmap step 7. This is not
library ABI/body/compile acceptance and does not close the rest of step 7 or
reopen Q-057–Q-059. The accepted Program, corpus, source tree and packed snapshot
are unchanged.

`docker/run.sh library-scope LIBRARY_OURLIB_SAPP` validates the Q-060 inventory,
selects exact unambiguously tagged entry-observed addresses, and audits current
Listing state through `STLibraryScope`/`STLibraryEvidenceAnalyzer`. Several
family arguments produce a deterministic library-set plan. Boundary inspection
does not expand selected targets; all mutations and legacy analyzers are disabled.

Accepted SAPP audit:

- 26 selected members out of 39 classified, 85 additional inspected function
  boundaries, 66 exact outward dependencies;
- 31,096 instructions, raw instruction p-code and references, 831 recursively
  inventoried datatypes and 2,496 components;
- 1,485 symbol/signature/slot shadow rows, including 309 protected rows (109
  on selected functions); symbol source and signature source are separate;
- 19/26 selected signatures have USER_DEFINED source; no such flag, nominal
  type or recovery tag is admitted as independent ABI evidence;
- seven PE import identities are independently bridged, 71 symbol rows have
  binary provenance only, and 1,407 semantic/name rows remain unproved;
- 33 complete-CFG callee-cleanup facts are available, but no full signature or
  semantic type is inferred from them; zero accepted ABI anchors is **not** a
  library-recovery convergence claim;
- 24 direct computed frontiers, 78 including transitive dependencies, two
  dynamic-import and two unclaimed-code frontiers; data-to-entry and
  data-to-interior-code pointers remain separate review classes;
- source-policy inventory finds 56 lexical USER_DEFINED sites in all analyzers,
  including ten potential trust shortcuts; existing application behavior is
  preserved rather than silently changing accepted inference;
- complete manifests, per-component/global refusal reasons, startup witnesses,
  dynamic-import edges, and the exact scope are published under
  `recovery/ST.exe/libraries/OURLIB/SAPP`; there are no apply proposals or body
  receipts in this stage.

Validation: real-snapshot deterministic regeneration, 208 unit tests, compilation
of 106 Java sources, manifest/tamper checks and byte-identical source project
before/after the read-only pass. See `docs/library-scope.md`.

The selected reference-body export/debt stage is Q-062 below. Evidence-replay
adapters remain a subsequent stage. Do not bulk-enable old analyzers, mutate
legacy protected state, reclassify library bodies as game code, substitute CRT
or begin SDL3 here.

### Q-062 Export scoped library references and measure actual debt

Status: complete as **reference export and debt accounting**, not library ABI,
body-build or runtime acceptance. Q-057–Q-059 and the accepted Program, game
corpus/source manifests and packed snapshot are unchanged.

`docker/run.sh library-reference LIBRARY_OURLIB_SAPP` verifies the Q-061 scope,
decompiles exactly its 26 selected members read-only, and publishes independent
address-named C/ASM pairs. `st_source_tree.py --library-reference` assembles a
separate 26-TU source reference without inherited recovery transforms, new casts,
fallback prototypes, stubs or local retyping. `LIBRARY_OURLIB_SAPP` ownership is
retained. Scope/body/source/debt manifests bind every input and artifact; the
library references are not appended to the accepted application build.

Result:

- all 26 selected members exported and compiler-checked independently, without
  an error cap; five compile and 21 fail;
- 68 errors: 22 missing intrinsic declarations, 18 image-label declarations,
  four pseudocode-piece spellings, five layout views, seven call-boundary and
  12 value-domain diagnostics;
- 46 default writable-string warnings are retained, not filtered;
- address-stable compiler rows and per-member outcomes are joined to a separate
  ABI review: 22 Listing/High signature text differences, seven complete
  CFG/RET-cleanup facts, 26 quarantined member ABIs and zero mutation proposals;
- real-snapshot repeat is byte-identical; 220 Python tests, all 107 Java sources,
  binding verification, hygiene checks and unchanged accepted input hashes pass.

Read `docs/library-reference.md` and
`recovery/ST.exe/libraries/OURLIB/SAPP/reference_debt/summary.json`.

### Q-063 Replay exact declaration and storage-view evidence for SAPP

Status: complete for safely replayable declaration/storage views; restricted
to the accepted Q-061 selection and its exact boundaries. `STLibraryViewFacts`
exports exact Clang token/SSA/image anchors;
`st_library_views.py` replays them against instruction/raw-p-code facts.
`docker/run.sh library-views LIBRARY_OURLIB_SAPP` uses the sole source writer
to apply proven representation adapters, preserving raw C/ASM and all ABIs.

The 49 assembly/layout candidates are fully classified: 18 exact image-label
uses, four local pieces and five gap-field accesses qualify; 22 INT3 sites stay
review-only because Ghidra emits a synthetic indirect call and return instead
of the actual resumable continuation. Do not declare `swi`, use abort, or drop
the tail without continuation/SSA proof. That distinct CFG task is Q-064.

Every baseline error has a diagnostic-coverage row. All seven call-boundary
and 12 value-domain rows have exact machine/token anchors, observed domains and
explicit recorded caller coverage. Six rows lack machine inspection of 28
distinct callers; no row receives an ABI/type mutation. Protected signatures
remain declarations, never independent evidence.

The unadapted compiler baseline is retained. A separately generated
declaration-only control exposes warnings previously suppressed by missing
image symbols; it cannot introduce new errors. The full view must not add a
diagnostic or increase errors/warnings relative to that control at any address.
Signature/protection text, selected TU coverage and the accepted game snapshot
remain unchanged. See `docs/library-reference.md` and the bound reports.

Actual result: 27 assembly/layout errors removed, **68 → 41 errors**;
**5 → 7 of 26 TUs** compile. The declaration-only control reports 50 errors and
64 warnings; the final view has 41 errors and the same 64 warnings. Eighteen
writable-string warnings were previously hidden behind unknown image symbols,
not introduced by storage views. All remaining errors are the 22 breakpoint,
seven call-boundary and 12 value-domain cases above. The accepted 328-TU game
and packed Program hashes are unchanged. Validation includes 236 Python tests,
108 Java sources, positive/negative storage-runtime fixtures and the scoped
compiler/proof gates. A full repeat produced byte-identical raw references,
normalized source, proofs and compiler reports. This is not library ABI acceptance.

### Q-064 Recover resumable library breakpoint continuations

Status: complete as a quarantined, session-local control-flow projection, not
library ABI or runtime acceptance. `docker/run.sh library-breakpoints
LIBRARY_OURLIB_SAPP` freshly decompiles the exact 26-member selection with
`STLibraryControlFlowView`. Only exact one-byte INT3 callback responses change:
the opaque output-free breakpoint continues at the next decoded instruction.
Every other instruction delegates to the unchanged default callback; the
authoritative Program and accepted game remain unchanged.

All 22 sites in 19 functions have complete token coverage and one verified
High CFG successor at the exact continuation. Non-INT3 call/return anchors,
direct targets, signatures/protection and all seven unaffected bodies are
unchanged. Per-address generic declarations/pointer towers do not increase.
The source helper executes a real resumable breakpoint, not abort or a stub;
an ILP32 SIGTRAP fixture exercises actual delivery and continuation.

Fresh storage proofs and the frozen Q-063 compiler baseline accompany the
independent `src/library-projections/OURLIB/SAPP` tree. The result is **18/26
compiling TUs, 19 errors, 64 warnings**: all 22 breakpoint errors removed, no
new diagnostic at any address. Raw C/ASM and Q-063's normalized reference are
retained. Read `docs/library-reference.md` for contracts and artifact roots.
Validation: 246 Python tests, all 110 Java sources, ILP32 real-breakpoint fixture,
byte-identical fresh machine/markup facts and proof-publication replay, both
library compiler gates, unchanged accepted game/corpus/snapshot hashes.

### Q-065 Close scoped SAPP boundary coverage and classify remaining ABI debt

Status: complete as a read-only evidence/inspection layer, not ABI repair.
`docker/run.sh library-boundary LIBRARY_OURLIB_SAPP` inspects 323 functions and
119,218 instructions, preserving the 26 selected library members. Exact SSA
producer and machine-wrapper discovery expands the former 28-caller estimate
to **212 additional callers**; all recorded callers for 15 relevant targets
are inspected, with 470 exact direct sites and zero missing recorded callers.
Computed/dynamic frontiers are not declared closed.

All 19 compiler errors have anchored proof/refusal rows. Two exact forwarding
wrappers and one all-path full-EAX constant-return callee additionally expose
one hidden `void` return conflict in `006E3A70`. No semantic prototype follows
from the compiler diagnostic or a `USER_DEFINED` flag. All mutation flags are
zero; the separate library source remains 18/26 compiling TUs, 19 errors and
64 warnings. The Program, accepted game/source, receipt and packed checkpoint
are unchanged. See `docs/library-boundary.md` for evidence contracts and reports.

Validation: 263 Python tests, the read-only/no-analysis runner, deterministic
plan/proof publication replay, complete report/CFG/summary reconstruction and
the unchanged Q-063/Q-064 proof/compiler gates. The existing 110 Java sources
remain unchanged by this stage.

### Q-066 Prove and repair scoped shared output/return boundaries

Status: in progress; the user approved bounded shared-helper changes with a
regression gate and automatic derivation rather than manual semantic types.
The first layer is `docker/run.sh library-return-trial`: independently derived
full-EAX wrapper returns, rollback-only dual decompilation, whole-Program
declaration/type checks, existing ABI fixtures and per-address compiler/source
readability controls. See `docs/library-return-trial.md`. This is not Q-066
closure, and no manual declaration is trusted merely because it is protected.

The verified first trial derived one full-EAX return (`006E3A70`), checked all
10,407 Program declarations and compiles 26 library TUs in each control. The
19 errors and 64 warnings are unchanged: the proved return contradiction was
compiler-hidden. Persistence was first verified in a fresh saved/reopened clone.
`return_trial_audit/` under the SAPP scope records the deterministic result,
not an acceptance receipt. Validation: 281 Python tests, 112 compiled Java
sources, existing ABI gate, per-address source/compiler checks and actual
stale-plan refusal. The common logging wrapper now stops on a failed shell
function step instead of continuing after a rejected gate.

That exact candidate has now been applied, saved, exported and packed in the
authoritative project. Program:
`c4cb73b9e7eb4f9456c4aaa2f2a5d83740c050050ae22cc5bb2332da0f8b5c14`;
source manifest:
`a4c3990e27805101777fa48238d54985606d04449afcabf3aa58536e638a0a2f`.
The corpus manifest and all game bodies are unchanged. ABI/export gates have
zero errors and warnings; all 328 game TUs compile; snapshot verification and
publication pass. This is an accepted return-only step, not Q-066 closure.
Warning-inclusive compilation of both the exact predecessor and this tree
finds 1,477 warnings with byte-identical diagnostic lists. The prior default
audit omitted warnings, so its zero-warning summary was not evidence of a
warning-free build. The accepted result is zero errors and no new warnings.
The current linker/library projections have been rebuilt through their owning
writers. `accepted_return_epoch.json` retains the original frozen compiler
controls byte-for-byte and permits only the exact accepted return transition.
The tooling-only source manifest at that checkpoint was
`a136f8a4c930a4048281da6d5d2531d81e270462d3678947e6dbfcd50b1df494`;
the tooling-only replay changes metadata, not the 339-file game payload.
See `docs/library-accepted-epochs.md`; never rehash a baseline manually.

The outgoing-effect layer is now implemented as `library-output-effects`.
It reconstructs incoming-frame provenance, exact indirect stores, all-return
must-write facts and local stack-argument witnesses from machine instructions.
Same-location reloads remain separate from same-value pointer evidence; caller
consumption and alias/lifetime obligations remain explicit. This audit alone
does not authorize a pointer-depth change or close Q-066. See
`docs/library-output-effects.md` for the replay and negative-test contracts.
The current replay covers 18 targets, five exact stores, eight forwarded
effects and 86 argument rows; all 19 diagnostics remain review-only. The
fixed-point boundary inspection now includes 324 functions, five transparent
wrappers and 474 exact direct callsites, with zero missing recorded callers.
The previously omitted `00581BF0` caller is included without expanding the
26-member library export/mutation selection. The public tooling suite passes
396 tests, including publication/replay/tampering, frame-reset, false-direct-
call, callee-cleanup and recursive-return controls. This is closed recorded
inspection, not completed ABI recovery.
The fresh return-only confirming analyzer produces zero proposals and
independently revalidates `006E3A70` as unchanged. This confirms that rule's
accepted repair; it does not exhaust the other output/layout/lifetime rules.

The independent register-role audit now proves `006E4540` has only a pointer,
zero or unchanged recursive full-EAX result at every reachable return, with
an independent memory-base witness. The exact callee-cleaned wrapper
`006E45A0` forwards that result. This closes the missing machine return-role
proof, not its concrete pointee/caller/lifetime obligations: both assignment
diagnostics remain open and no pointer prototype has been applied. The rule
rejects recursive bootstrapping, mixed/double cleanup, unknown exit domains,
implicit callee-saved preservation and same-location reload identity.
Read-only confirming inspection and report replay pass; all 339 accepted game
source payloads and Program/corpus/snapshot identities remain unchanged.

Continue with the exact output-buffer
and forwarded-EAX chains from Q-065, including their complete caller coverage.
Prove entry storage, pointee writes and post-call lifetimes independently;
return and output-buffer changes must be assessed together so fixing one error
does not expose an unrecorded void-value contradiction. Follow with the
linked-list helper domains and consumer-local payload views, not global DArray
retypes. The former lock-helper label was a legacy assumption, not machine evidence.

Keep protected/manual/imported work intact and review exact transitions where
needed. Any approved mutation requires the ABI gate, fresh accepted export,
source generation, full game/library compiler and readability gates, confirming
no-change pass and verified snapshot. Do not re-open Q-057–Q-059 generally,
cast a `void *` slot into a callable, or enable mass library recovery.

Remaining SAPP compiler debt is grouped by the proof which must close it, not
by suggested casts: two lookup-output arguments; five linked-node/head-slot
arguments or local views; two forwarded recursive-search return assignments;
five owner-field pointer assignments; two diagnostics at one callable slot;
two container-payload views; and one incoming message-buffer argument.
These are 19 diagnostics, not 19 independent prototype edits. In particular,
the recursive-search result needs an all-return machine proof, including its
recursive edges, and the output chains need the additional caller exposed by
the effect audit. Neither a generic callee signature nor a caller's nominal
structure is an independent return/pointee anchor.

The additional machine-proven stack obligation now has a generic source-view
rule. Both `006E5580` and `006E5D90` zero 32 bytes while High declares only a
16-byte array. The rule retains the neutral word carrier and zero loop, widens
the exact footprint, and represents three contained scalar stores in those
same bytes. Eight source edits are admitted only with complete frame, raw
width, High cursor, object-boundary and unprotected subspan proofs. These are
quarantined source views, not persistent stack retypes or semantic message
arrays. See `docs/library-stack-storage.md`; compiler success alone would not
have detected this out-of-bounds/storage-alias defect.
The projection/compiler replay passes with 35 total storage adapters and the
same 19 errors/64 warnings. Exactly two C++ bodies change, with unchanged
headers/signatures and per-address nonincrease. One existing argument error
changes its displayed carrier length; both diagnostics and the identical
machine argument anchor remain explicit in the gate. No baseline is replaced
and that incoming-ABI obligation remains open.
The final read-only confirming analysis has zero new return proposals; source
reuse/binding and packed-snapshot verification pass with the same Program and
corpus. This accepts the bounded stack/consumer-proof step, not Q-066 closure.

The return-consumer slice now covers all 12 recorded root/wrapper sites. Six
register slices close; six retain seven explicit call-boundary frontiers.
Twelve exact dword accesses cover offsets 0/4/8; five rows retain outgoing
argument or return forwarding. No concrete pointee or pointer-return ABI is
applied from this geometry. Continue from the exact callee argument and
register-preservation obligations in `output_effect_audit/return_frontiers.tsv`,
not from the current `AnonShape` name. See `docs/library-output-effects.md`.

The next read-only checkpoint binds three exact returned-word pushes to the
first entry-dominating loads in two downstream callees. Six machine dword
accesses independently establish address use. The callee slices retain their
recursive/computed-call and restoration obligations, and all 19 compiler rows
remain open. The new caller-coverage ledger is separate from those three
selected value-flow edges. The shared register-slice refactor retains every
pre-existing result-consumer report; 405 tests cover prefix/alias/CFG refusal
and deterministic replay. No Program or generated source change is accepted
by this evidence-only step.

The bounded shared-parameter trial now probes 36 incoming words, deriving four
coupled hypotheses from exact address and pointer-storage transport rather than
nominal types. It captures 54 functions per control, all 47 recorded callsites,
and 94 per-parameter transport rows (77 unresolved origins remain explicit).
The public `void **` candidate is rejected: it contaminates a caller's following
count/payload words and introduces generic locals in that caller and the helper.
The accepted Program/corpus/source stay unchanged; this is not a reduction of
the 19 library errors. Next: a private exact link-slot/prefix view with neutral
heterogeneous-node boundaries, then complete shared game/library compiler
controls. No parameter promotion is available.
See `docs/library-parameter-trial.md` for the rollback and refusal contracts.

The callable-slot debt has an exact forwarding lead: the physical App table
cell `0079E174` points at thunk `00402B44`, resolving to `0056A820`. That body
is precisely `MOV EAX,[ECX]; JMP [EAX+4]`, forwarding to slot 4 of the same
receiver's vtable without a receiver adjustment. The STApp table cell
`0079B0B0` uses the same thunk. Derive this pattern structurally, not from these
addresses. Before typing slot 8, independently revalidate the physical slot-4
ABI and all applicable table/consumer coverage: copying its current generic
return or a manually protected function-pointer declaration is not proof.
Do not replace the runtime dispatch with a hard-coded direct call.

The source-ABI transport checkpoint fixes a separate Windows-build defect:
Ghidra elides its default `__stdcall`, and source assembly previously copied
that omission into 1,165 game definitions and their header declarations. It
also dropped one cdecl declaration. The shared game/library writer now retains
the exact metadata convention and refuses explicit disagreements. No Program,
physical type, expression or ownership changes are inferred from this fix.
The exact-delta gate covers 339 files (63 TUs receive attribute insertions);
all 328 TUs compile with zero errors and no increase over 1,477 warnings.
The current source manifest is
`039372cd86cee3692fcf3c0268b242f9aba18b25d7a193b5dae06b492f928a72`.
The dedicated source audit has 14,786 matching rows and 656 review rows:
105 unsized callee-cleaned varargs declarations and the declaration/body
representations of 405 unknown Listing ABIs. None is silently made cdecl or
declared ABI-complete. Native i386 COFF tests reject the syntax-valid missing-
stdcall negative control by symbol decoration and `RET` cleanup. See
`docs/source-abi-transport.md`; the frozen library debt remains unchanged and
the private link-slot and other Q-066 compiler blockers are still open.

The follow-up opaque-parameter control is also rejected. The trial now refuses
public `void **` proposals, even when one pointer-bearing cell is proved, and
tests only `void *`. This still exposes private cursor/stack-storage debt at
six addresses: `006B9910`, `0054EB20`, `006E3DD0`, `006E53A0`, `006E5970`,
`006E5C70`. The first is a private word-cell traversal; the second is a paired
REP byte-copy lifetime; the last four contain address-only four-byte stack
cells. Keep these three proofs separate in the next coupled trial. Both
repeated controls restore the accepted Program/project bytes and leave the
19 library errors unchanged. No opaque parameter candidate has been accepted
or persisted. See `docs/library-parameter-trial.md`.

The coupled private-local probe is implemented as
`library-private-parameter-trial`. It derives candidates from the sealed opaque
control and exact machine/SSA domains, with no address list or public record.
Three byte cursors and two private word-cell cursors now survive fresh Ghidra
decompilation. The word cells require an early normalized LOAD hash; late
decompiler hashes preserved names while silently rejecting the types.
An unmatched sixth initial candidate remains unapplied. The complete coupled
candidate still fails readability at the four address-only stack-cell callers
listed above. The accepted Program, corpus, source and 19-error SAPP baseline
are unchanged. Next: exact stack-cell/argument-alias proof, then complete shared
compiler controls. A successful private attachment alone is not ABI/provider
acceptance and does not close Q-066.

The following stack-cell layer closes that structural/readability rejection.
All four address-only locals now have complete physical-LEA/helper-use proofs
for one pointer-bearing word; adjacent count/payload storage and protected
locals are unchanged. Exact image-vs-stack separation, bounded stack-coordinate
proofs and two independently byte-verified finite switches close the former
argument-alias gaps. The coupled control passes with four opaque parameters
and nine private local views over 54 functions. It still rolls back and has
no compiler/provider acceptance. The accepted Program, source and 19-error
SAPP baseline remain unchanged. Next: complete shared game/library compiler
controls, then exact guarded promotion only if those controls also pass.
See `docs/library-parameter-trial.md`; 492 public tests and all 127 Java sources
pass, including an actual fresh-decompile/rollback run.

The full-game export control rejects that structural candidate before source
generation: `006C1BA0` and `006C1F90` each gain one raw pointer-offset expression.
Both were already in the 54-function raw trial; its narrower readability metric
had missed the propagated `short *` view from adjacent `006A5E90`. The ordinary
whole-corpus gate catches it without any policy change. Program semantics and
project bytes are restored; accepted corpus/source/SAPP debt remain unchanged.
Do not promote the private candidate or relabel its failed receipt. The next
bounded inspection follows the regressed value's adjacent declarations and
recorded callers using `library-trial-frontier`, then requires an independently
proved private/neutral view before repeating all shared controls. Details and
commands are in `docs/library-parameter-trial.md`.

The function-private recursive-prefix attachment control now passes for both
regressed loops. Two separately owned 60-byte prefixes and three exact LOAD
anchors restore typed link/field spelling at `006C1BA0` and `006C1F90`; all
rendered instances pass fresh whole-family machine/High reproof. Relative to
the coupled control, existing declarations/types are unchanged apart from the exact new private records,
their pointers and new locals. The experimental fingerprint is
`d08204509a9a017b4fc649609d1b4b46b30a08ae87d23a1707a88d60374af756`.
Everything rolls back, including project bytes. This is still not Q-066
acceptance: the exact combined candidate needs full game/library source,
compiler and ABI controls. The accepted SAPP baseline remains 19 errors / 64
warnings. See `docs/library-private-prefixes.md`.

The subsequent whole-game export reproduces that candidate and passes its
ordinary export/ABI gates, but review still rejects it: `0054EEE0` loses its
bulk-copy normalization and `00672F00` gains short-scaled transport reads.
Total undefined occurrences grow from 14,577 to 14,582. The costly before-source
render was stopped after these findings; no completed compiler or library
acceptance is claimed. Program semantics/project bytes are restored and all
accepted artifacts remain unchanged.

The full-source trial now has an early deterministic presentation gate for
total undefined growth and per-address bulk-copy loss. Exact explicit byte
increments are supported by the shared copy/zero spelling parser; complete
loop tests also reject one-byte steps incorrectly presented as word steps.
Next: independently prove the remaining private image-rooted transport view,
then rerun the complete coupled game/library controls. Keep the 19-error SAPP
baseline; Q-066 and the 176-member library build are not complete.

The image-transport follow-up remains refused: eleven exact dword fields
prove a 48-byte private prefix in `00672F00`, but the actual normalized/High
attachment is unstable. A complete register-lifetime alternative stops at
the unresolved indirect callback `00672F17`; do not fabricate a preserved
register contract. All trials restore the accepted Program, with no accepted
source or SAPP debt change.

The fresh read-only 1,763-function frontier now includes a separately manifested
nullable-word-forwarder audit. It proves unchanged guarded transport in
`006A5E90 -> 00405D8A -> 006A4950` and covers all 140 recorded direct callsites.
119 caller values remain unresolved and 21 are incoming-stack transports.
The existing `short *` is not directly dereferenced in the wrapper, but this
alone proves neither a replacement public pointer domain nor a return ABI.
The audit remains `review`, `apply=0`, with exact machine and refusal witnesses.
Before eventual persistence, the complete 54-function coupled control must
cover 23 game bodies and 31 library bodies (26 SAPP, two DDX, three SND), not
only the selected SAPP source projection. Q-066 remains open.

The exact neutral pointer-word store follow-up is accepted as a quarantined
representation layer: five independent direct-CALL/EAX/dword-MOV proofs remove
five errors across two SAPP functions without a field or prototype mutation.
The resumable-breakpoint projection now compiles **20/26 TUs**, retaining
**14 errors and 64 warnings**; the plain reference with storage views retains
36 errors and the same 64 warnings. Per-address diagnostic gates pass and the
original baseline files are preserved. Owner-layout and producer-ABI debt is
not discharged by these object-representation copies.

The word-store checkpoint's game source manifest was
`37700d21e8e3cc3ee635ed715ba378b6ddb5884e075e01f791c1955815696a39`:
all 339 payload files are byte-equivalent to its predecessor, and a fresh
328-TU warning-inclusive audit retains zero errors / 1,477 existing warnings
with per-address nonincrease. Program, corpus and packed snapshot are unchanged.
The accepted return epoch was independently replayed, not manually rebound.
Its pure inventory guard no longer imports the optional source adapters;
historical adapter proofs must reproduce exactly before new candidates can be
checked through their separate ordinary gates. Q-066 and Q-067 remain open.

The bounded physical-table follow-up now reads 14 image cells across two
tables, with 123 functions / 31,619 instructions inspected read-only. One exact
virtual tail and both raw-JMP alias chains are independently reproduced; a
Listing CALL_RETURN override no longer obscures the raw transfer. Both target
CFGs retain resumable-INT3 and return-contract obligations. No slot type or
prototype has been applied, and the current 14-error SAPP debt is unchanged.
See `library-virtual-tails.md`; this is proof infrastructure, not Q-066 closure.

The saved-frame follow-up independently proves the recursive root, wrapper and
child walker contracts, including all-return EBX/ESI/EDI/EBP restoration and
8/4/4-byte cleanup. Three of seven existing call frontiers now have machine
frame-preservation proof; argument roles, memory effects and post-call lifetime
remain separate and all seven original review rows remain. SAPP still has 14
errors, with no Program or source payload mutation. Q-066 remains open.

The independent entry-register layer adds 12 no-use-before-definition proofs
for EAX/EBX/ESI/EDI in those three functions. Saved-state-only PUSH/POP is not a
semantic input, but any smaller saved-word read, overwrite or argument use
refuses the frame prerequisite. Compose this with caller argument domains
before continuing return-value lifetimes. Compiler debt and all seven original
call frontiers remain unchanged; these facts do not close Q-066 by themselves.

The composed machine-consumer layer proves one whole incoming pointer domain
and six exact call crossings, retaining the standalone audit as a control.
Lookup result slices improve from six closed/six review to eight closed/four
review. Three newly reached downstream calls remain explicit, while a separate
entry-prefix proof ends an untransported volatile input before any read. Six
call frontiers remain; none is erased to improve a metric. Cyclic domain invariance is not
a termination proof. Public return/pointee, remaining callbacks and shared
output obligations still prevent Q-066 closure and leave SAPP's 14 errors.

The subsequent compiler-preflight checkpoint rejects incomparable controls
before TU compilation and still runs the ordinary final diagnostic gate.
Its source manifest is
`8cfdc63897bf450ebf8bae10d78e3eb4dbcd0b39808a76df379d9cfbdc1fe9c7`;
339-file equivalence, 328/328 passing TUs, zero errors and the same 1,477 warnings
are independently verified. The return-epoch replay separately accounts for
the five previously proved STORE repairs and one neutral carrier-extent change,
without editing any historical source or compiler control. All 592 tests and
Java neutral contracts pass. No Program/corpus/snapshot semantics changed;
Q-066/Q-067 remain open and SAPP retains its 14-error debt.

The table-target continuation layer independently captures 11 terminal targets
and proves eight exact resumable INT3 edges. Both delegated cleanup CFGs now
have unanimous zero-byte RET cleanup on two return sites each, while their raw
CFG refusal remains visible. This is neither `void` return proof nor callback
ABI acceptance: receiver origin, incoming domains and return-use obligations
remain open. All 596 tests, 134-source Java compilation and the real read-only
provider capture pass; the accepted game source is unchanged and reusable.
SAPP still has 14 errors, and Q-066/Q-067 remain open.

The generic volatile-prefix rule now crosses fixed stack allocation and another
register's self-zero without treating either as an implicit EAX/EDX input.
Seventeen independently replayed input-kill facts include both delegated
targets' EAX and EDX. Calls, saved/forwarded bits, dynamic/partial stack changes
and unknown instructions remain refusals. All 597 tests pass; this is not a
complete callback prototype and does not reduce or reset the 14-error debt.

The fixed-output follow-up distinguishes exact storage from inferred values:
two root four-byte output cells, six transparent wrapper cells and 18 caller
witnesses. Both outputs are written on exact zero EAX only under a non-null
output argument; error paths leave the old value intact. The independently
proved stack-coordinate option recovers two disjoint caller argument witnesses
previously blocked by local initialization. Heap reload aliasing, complete
guarded caller consumption and output value types remain open; no parameter
or Program changes are accepted and the 14 compiler errors are not hidden by
casts or erased known-width boundaries. See `library-output-effects.md`.
All 607 tests / Java neutral contracts, independent report replay and the exact
339-file game-source reuse check pass; existing effect/return tables and all
accepted Program/corpus/source/snapshot identities remain unchanged.

The next output-layer proof distinguishes seven guarded reloads from a complete
caller lifetime: eleven call/escape frontiers remain. One terminal object-word
output and four wrappers satisfy null-only identity, exact zero-status write
and private-epilogue ordering; the index output correctly refuses because work
follows its store. The next bounded implementation is a proof-bound scratch
word/copy-back adapter, with exact caller markup and alias/order controls.
No public type, Program change or compiler-error reduction follows from these
audit facts alone.

The terminal-word source adapter now binds two exact caller expressions to
their CALL/High/markup and unprotected stack cells. It preserves the existing
local and public ABI, calls once, and copies four representation bytes only
under the proved success discriminator. ILP32 executable controls retain null,
failure and earlier-output aliases; non-terminal or identity-sensitive outputs
refuse substitution. Plain SAPP views drop from 36 to 34 errors, and the
resumable-INT3 projection from 14 to 12; both retain 64 warnings and pass their
per-address gates. Twenty of 26 TUs pass; five call-boundary and seven
value-domain errors still prevent closure. Full machine/epoch replay passes;
no additional Program type is accepted. Seven transport-view review roots
now survive removal of their compiler errors, separately from the 12 real
diagnostics. The exact root/forwarded output proofs and seven guarded reloads
remain visible; none of the eleven call/escape frontiers is erased. Inspection
covers 324 functions and 18 targets with no missing recorded callers, while
selected export membership stays at 26. The accepted-epoch ledger records the
two output repairs in addition to five prior stores and one carrier extent;
all original controls are unchanged.

The associated source-generation search/index and bounded lexical-cache
optimizations pass exact 339-file equivalence, including audit facts. All 328
game TUs retain zero errors and the same 1,477 warnings; all 630 contract tests
and Java contracts pass. The new producer-only source manifest is
`8919dffab1ab5d3ca750ba6f48a8e2e7d48b84f17692bb9201c4e11082380505`.
The Program, corpus and packed snapshot are unchanged.

The next accepted representation layer preserves the address of a proved
neutral stack carrier through an unchanged generic argument word. Exact
machine LEA/PUSH, High/markup, callee dword-slot and normal-return cleanup
facts admit call `006E5E3D`; no semantic type, parameter or Program change is
made. The 32-bit helper copies address bits and rejects incompatible widths
and input domains. SAPP's resumable projection now has **11 errors / 64
warnings, 20/26 passing TUs**; the unadapted/plain controls are unchanged.
Four call-boundary and seven value-domain errors still prevent Q-066 closure.

The historical argument error is retained with its exact original array
declaration and machine call. The ledger replaces its surviving-extent
comparison with the independently replayed argument-representation repair,
not a new compiler baseline. Eight representation obligations survive alongside
11 real diagnostics; inspection remains at 324 functions / 18 targets, with
zero missing recorded callers. All eleven output call/escape frontiers remain.
Full boundary/virtual/output and accepted-epoch replays pass. All 339 game
source payloads and audit facts are byte-equivalent; 328/328 game TUs retain
zero errors and the same 1,477 warnings, and the ELF32 discovery probe still
covers every TU. The 638 Python contracts pass. Current producer-only source
manifest: `c0e143d03e1bc1084aa28a863f1141ae6193f290fdd86a6bd0f5baef20d869af`.
The Program, corpus and packed snapshot are unchanged. Q-066/Q-067 remain open.

The corresponding signed/unsigned word-cell checkpoint closes three further
SAPP diagnostics. Exact member-address/High/machine coordinates and complete
call-free offset-zero dword consumers admit only corresponding integer views;
the original local and public signatures remain unchanged. It neither recovers
a node type nor permits pointer-cell, float, array-walk or arbitrary casts.
The frozen ledger retains all three original diagnostics at `006E3EBF`,
`006E3EC6` and `006E3FC1`; each repaired site remains a boundary-review root.

The resumable projection now has **8 errors / 64 warnings, 20/26 passing TUs**;
plain views have 31 errors / 64 warnings. The raw reference remains unchanged.
The remaining errors comprise two call-boundary and six value-domain cases;
eleven representation obligations are not mistaken for accepted ABI contracts.
The complete 339-file game payload and audit facts remain byte-equivalent,
328/328 game TUs retain zero errors / 1,477 warnings, and the ELF32 discovery
probe retains full TU coverage. All 646 Python contracts pass, including real
optimized ILP32 signed/unsigned alias and rejection fixtures. Current source
manifest: `bac426ae1b7447152a6bdb685a0e7885aca5f447763d6abae2fc5638e1e3f38c`.
Program, corpus and packed snapshot are unchanged. Q-066/Q-067 remain open.

Next, close the shared link-cell memory contract and its exact consumers as a
coupled candidate. Do not extend the signed-word view to `Node **`/`void **`.
The tooling producer-dependency bottleneck is now addressed by deferred
library imports and mode-bound identities. The game binds its 16-file active
closure; libraries retain the full 42-file closure. Shared transitive imports
are never excluded. A real isolated library-leaf edit preserves accepted game
reuse and invalidates the library identity; a shared edit refuses game reuse.
All 652 contracts pass, including fresh-interpreter facade compatibility and
negative invalidation fixtures. Every one of the 339 game payloads/audit facts
is byte-equivalent, and all 328 TUs retain zero errors / 1,477 warnings under
the complete per-address compiler control. Current producer-only source
manifest: `35b0ea5fa1d7aec0d9c73b0bb39122a46a862bc33ef1f8b2895ecc5632eacdf6`.
Complete accepted-epoch, linker inventory and SAPP reference/view/breakpoint/
boundary/virtual-tail/output replays pass with unchanged semantic payloads,
eight compiler errors and eleven representation obligations. The packed
checkpoint and live Program fingerprint are unchanged.
This is not a library-body or ABI acceptance and does not close Q-066/Q-067.

The next bounded preflight selects the two machine-proved pointer-cell roots
only, retaining the other two safe parameter-domain proposals as deferred.
It inspects the same 54 functions and passes the existing declaration/type,
ABI-fixture, call-anchor and per-address readability controls with no local
changes. Candidate `77d722c3f1d85de8f22db8430dea7d0c111c26da6de8aceb7595b90e9c431de2`
is rolled back, not accepted. The new parameter-only full-source facade shares
the old corpus and failure-time SSA controls instead of manufacturing private
proofs. Both isolated exports and the ABI fixtures pass; source compilation
has not yet passed. Its disk preflight/replay separation is covered by tests.

The full experiment also exposes an earlier unaccepted presentation refresh:
existing compiler loops in 15 functions now fold under the current exporter. Accept that
unchanged-Program corpus/source/compiler baseline separately before repeating
the parameter trial. Complete shared compilation then needs 22 game plus 32
library bodies, not just the original 26-member SAPP selection. Other proved
parameter contradictions remain open. All 661 Python contracts, Java compilation
of 136 sources and real provider loading of 119 scripts / 17 helpers pass.

The corpus-only refresh and confirming export now retain Program `c4cb73...`
with corpus `9aff001cb9de74f730baa1de2dc199799a7cf79ca4a8f0cfc99fab4008f8b8d4`;
the confirming export/ABI gates have no errors or warnings. Eight generated
game TUs change. Full warning-inclusive compilation retains zero errors and
1,477 warnings across 328 TUs; per-address compiler and accepted-epoch replay
pass. Current game source manifest is
`2bf6da7ec5f184f623b5f5467f5ed982ac20251a5fa18d55d4f38b4b275539d2`.
Dependent linker/library replay passes with the same eight SAPP errors and
eleven representation obligations. Snapshot verification retains the exact
accepted Program and packed bytes. The old/new renderer passes the strict
40-payload / 26-TU equivalence gate on one current sealed input. No new
database candidate is accepted by this text-only refresh.
The completed 54-function pointer-cell experiment changes only two parameters
and rolls the Program back exactly. Both full 328-TU game controls have zero
errors and 1,711 warnings under the trial's stricter writable-string flag set;
the ordinary accepted audit remains 0 / 1,477. The 32 affected library bodies
retain 108 -> 104 errors and 74 -> 74 warnings, with no new per-address
diagnostic or readability loss. Original SAPP bodies reproduce the frozen
eight-error baseline and improve to six. The six additional library callers
reveal 100 -> 98 errors which must remain in the acceptance scope.

An initial compiler-adapter failure exposed a selection/boundary mismatch in
its INT3 evidence reader. The corrected input-only projection uses the complete
verified machine boundary and the exact trial phase's declarations; all owners,
machine bytes and physical types remain unchanged. Only the previously
unsuccessful compiler consumer changed. Its retained-tool continuation replays
the complete historical source/game controls without re-exporting or rehashing
their acceptance artifacts. `st_library_parameter_control.py` independently
checks the finished controls without source generation or recompilation.

No parameter candidate is persisted and Q-066 remains open. Next: exact
guarded promotion and composed accepted-epoch handling, followed by the
remaining node-domain, return, output and callable obligations. Candidate
library debt is 51 undeclared identifiers, 27 assignments, 22 missing members,
two argument errors and two void/callable errors; no caller is dropped merely
because its body lies outside the original 26-member SAPP selection.
The independent finished-control replay and all 679 container tests pass;
canonical Program/corpus/source payloads remain unchanged by this correction.

The exact two-parameter candidate now also passes the persistent clone test:
fresh rollback artifacts match the completed compiler trial byte-for-byte,
the repeated ABI fixture gate has zero errors/warnings, actual saving succeeds,
and a read-only reopen reproduces Program `77d722c3...`. The authoritative
project bytes remain unchanged. The applier rejects the authoritative project
in a real negative test before creating any application output. All 137 Java
sources compile, 120 scripts / 17 helpers load, and 685 container tests pass.
This closes the saved-clone prerequisite, not Q-066. Guarded live promotion
and a composed accepted-epoch protocol are the coupled next layer before
publishing this candidate; the existing return-only epoch is not overwritten.

The predecessor-control preservation prerequisite now passes as well. A
deterministic compressed history replays the original verifier against all
107,725 retained input files in a relocated temporary checkout, including both
complete compiler controls and the saved/reopened clone. Raw-read observation
closes the two real missing-input refusals (snapshot metadata and a preflight
fingerprint). The 694 container contracts pass. This preserves reproducible
ancestry for the forthcoming composed transition; it does not authorize live
mutation, publish a successor epoch or close Q-066.

Guarded live promotion and composed declaration ancestry were first validated
without changing the authoritative Program. The common applier passes
another exact saved/reopened clone control after refactoring; 138 Java sources
compile, 121 scripts / 17 helpers load and 704 container tests pass. The live
promotion's read-only preparation passes, and a real wrong-project negative
refuses the live entry before output with unchanged clone bytes. The initial
live command required separate persistence authorization before Ghidra could
start. Subsequent user authorization permitted the guarded path; the trial
contract and clone guards were not relaxed.

The exact live transition is now accepted: only parameter ordinal 0 of
`006B98C0` and `006B9910` changes to neutral `void *`. Fresh rollback/ABI proof,
actual save and read-only reopen reproduce Program
`77d722c3f1d85de8f22db8430dea7d0c111c26da6de8aceb7595b90e9c431de2`.
Ordinary export has zero errors/warnings, all 328 game TUs compile with zero
errors and 1,477 existing warnings, and the per-address compiler gate passes.
Corpus is `d0efed2ac742e75c450289527769023715e2aab9012e7294ba0d4da9b082035c`;
source is `d990d98e2a6676452c8d8e2980b175443041580e09f756ca41d88c97de5bb9ce`.
Reimport verifies the published packed Program
`cf518d2016db13ce2ff22354e8d8f062a73a186f006faf14f7775b586bc3f5c6`.
The independently replayed `accepted_declaration_epoch.json` retains the old
return capsule and frozen debt; ordinary library consumers use the composed
chain. This accepts the parameter step, not the whole library ABI/provider.

The complete coupled library control remains 108 -> 104 errors / 74 warnings
across 32 bodies. Within the original 26 SAPP members, eight errors become six:
two return-domain errors (`006E3DD0`, `006E4650`), two void/callable errors
(`006E4FC0`), and two message/data assignments (`006E5D90`). Keep all eleven
representation obligations and existing computed-call/return frontiers.
Q-066 remains open; the next candidate needs independent machine evidence,
not casts, a reset baseline or new public semantic records.
The fresh normal library replay reproduces six errors / 64 warnings and
22/26 passing SAPP TUs. Plain views retain 29 errors / 64 warnings; the raw
reference has 63 errors / 46 warnings. Frozen controls remain unchanged.
That replay exposed a review-continuity bug: three corresponding-word roots
vanished when neutral parameter declarations removed their source adapters.
The validated epoch now preserves their exact historical proof identities and
fresh machine anchors, without reapplying a helper or inventing a High lifetime.
The confirming audit retains all 11 obligations, 324 functions, 18 relevant
targets and 474 exact direct callsites, with zero missing recorded callers.
All 716 Python tests and Java neutral/export/image-anchor contracts pass.
The downstream output-effect report carries explicit origin/proof identity
instead of classifying review entries by their ID prefix; it retains the same
six diagnostics and eleven obligations after an independent replay.

### Q-067 Build the internal-library surface required by the startup closure

Status: authorized, follows Q-066. Select members from the accepted linker
inventory rather than a manually maintained address list. The current recorded
entry closure contains **176 DKW/Ourlib bodies across 26 families**, including
the 26-member SAPP selection. The other excluded closure bodies are 250 MSVCRT
and one Win32/COM-support entry; they belong to the separate CRT/platform
provider layer, not automatic copying into the internal-library build.

Proceed by dependency groups: exact scoped reference export, machine-derived
boundary repairs, independent per-member compilation, then Windows/x86 COFF
objects and deterministic archives. Preserve library ownership, explicit data,
import/callback/registration dependencies, and unresolved runtime frontiers.
Neither a source basename nor a successful archive operation accepts an ABI.
Use selective exact assembly only with relocation, byte/disassembly, call-graph
and ABI controls as specified in the post-recovery roadmap.

Every accepted group requires a manifest bound to the actual Program/corpus,
an explicit public-symbol/provider ledger, complete compiler/object coverage,
and no arbitrary stub or zero definition. Commit each independently accepted
group with ordinary commit timestamps. Full game export/source/ABI/readability
gates and a verified snapshot accompany any persistent shared-Program change.
Recorded-edge closure remains an inspection scope, not runtime completeness.
The container's independent ILP32 Linux audit remains in place. LLVM 18.1.3
COFF/archive/link tools are now provisioned as a separate fixture prerequisite;
see `windows-x86-toolchain.md`. The SDK-free control verifies exact i386 COFF
members, symbol decoration, calling-convention/packed/x87 fixtures, deterministic
archives, a real PE32 fixture link and refusal when its providers are missing.
It neither builds a recovered library nor supplies Microsoft C++ headers/CRT.
The actual control passes twice with byte-identical artifacts and a rejected
missing-provider link; the full SDK/CRT acceptance command still refuses.
410 public tests and a read-only Ghidra smoke pass. Replaying all 328 game TUs
on the rebuilt image retains zero errors, all 1,477 existing warnings and
per-address nonincrease. No accepted game/Program artifact changes.
An ordinary C++17/SDK `/MT` profile still requires separately licensed, pinned
Microsoft components and complete runtime/link controls. The user has selected a Linux-hosted
cross-build, not a required Windows build machine. Provision native Linux
`clang-cl`, `lld-link` and `llvm-lib` with a pinned compatible Microsoft
CRT/STL and Windows SDK for `i686-pc-windows-msvc`; retain the planned `/MT`
runtime profile. Validate the complete C++/COFF/archive/PE fixture chain before
claiming a Windows library build. This choice does not make modern CRT/EH
contracts interchangeable with VC6. The probe objects/logs are ignored; they
are not game providers or implementations. See the selected profile in
`post-q059-build-runtime-port-roadmap.md`.

Wine is the future execution layer, separate from Docker cross-compilation.
Its installation is deferred until a meaningful runtime smoke target exists;
the user's existing macOS Whisky-fork setup remains untouched. This decision
removes the pending build-host choice, not the remaining Q-066 proof work or
the remaining SDK/runtime provisioning work. No recovered library build or Wine run is accepted
by this planning update.

## Definition of done for one queue item

- No embedded ST image address or hand-authored type/name allow-list in the
  heuristic.
- Analyzer proposal explains machine/decompiler evidence and conflicts.
- Applier preserves manual/imported/stale baselines and is transactionally
  idempotent.
- All Java scripts compile together against Ghidra 12.1.2/JDK 21 outside
  `scripts/`.
- A fresh decompile confirms the database effect; exporter rewriting is not
  accepted as proof of a recovered semantic type.
- `git diff --check` passes and `export_receipt.json` is `passed` with no hard
  regression.
