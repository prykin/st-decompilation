# Submarine Titans Decompilation — current LLM handoff

> The committed database checkpoint for this revision is `ghidra/ST.exe.gzf`; `proj/` is ignored local working state.

Read `AGENTS.md` first. The Ghidra database is authoritative;
`recovery/` and `decomp/` are generated, reviewable projections. Do not
hand-edit generated output to invent facts which belong in Ghidra or a recovery
script.

## Environment

- Source synchronization is Git/LFS through `origin`; never use or inspect a
  network mirror. Treat the current physical Git checkout as `<repo>` and do
  not record its host path in tracked output.
- The preferred runner is `docker/run.sh`. Compose supplies pinned Ghidra
  12.1.2, JDK 21, Python, Clang, and Git LFS. The checkout is `/workspace` in
  the container and `.git` is mounted read-only.
- Root `.env` is the ignored machine profile. `.st-local/` contains ignored
  outer logs, compiler output, and a credential-free Docker CLI directory.
- The verified tracked database checkpoint is `ghidra/ST.exe.gzf`; the expanded
  working project `proj/st.gpr` is local and ignored. A fresh checkout runs
  `docker/run.sh project-hydrate` before `doctor`, `build-scripts`, and
  `headless-smoke`. Recovery output is `recovery/ST.exe` and the LLM corpus is
  `decomp/ST.exe`.
- `docker/run.sh snapshot` writes an ignored hash-named packed Ghidra Program;
  `snapshot-verify` imports it into a temporary read-only project and verifies
  the exact semantic fingerprint without changing `proj/st.rep`.
  `snapshot-publish` requires a matching passed export and updates the
  deterministic Git/LFS checkpoint only when Program semantics changed.
- Original executable: `bin/ST.exe` (ignored; never commit).
- A direct macOS Ghidra installation is only an optional fallback. Its ignored
  `.st-local/environment.conf` is valid only for the checkout that created it;
  long host-side runs still require a sleep assertion.

The scripts are ordinary Ghidra Java scripts compiled on demand, not a Gradle
extension. `STRecoveryLauncher` infers repository paths and orchestrates the
pipeline.

## Working policy

The target is readable, eventually buildable source for the original 32-bit
MSVC/x86 game. Prefer general, evidence-driven heuristics over address-specific
patches. Apply semantic facts to Ghidra when safe; use exporter normalization
only for exact compiler/decompiler presentation artifacts.

Never bulk-enable `apply=0`. Preserve `USER_DEFINED`, `IMPORTED`, edited
generated types, stale baselines, and explicit conflicts. Inspect the recursive
corpus and reports, not one convenient `decomp.c`. Do not claim a source change
affected Ghidra until the actual mutating run, database save and generated
reports have been checked.

## Current authoritative state

The user authorized the exact parameter-promotion step. It is now applied,
saved, reopened, exported, compiled and published as a composed declaration
epoch. Only ordinal 0 of `006B98C0` (`/int *` -> `/void *`) and `006B9910`
(`/undefined4 *` -> `/void *`) changed. There are no new semantic records,
physical types, return contracts, names or local/storage changes.

| Accepted artifact | SHA-256 |
| --- | --- |
| Program | `77d722c3f1d85de8f22db8430dea7d0c111c26da6de8aceb7595b90e9c431de2` |
| Corpus manifest | `d0efed2ac742e75c450289527769023715e2aab9012e7294ba0d4da9b082035c` |
| Source manifest | `d990d98e2a6676452c8d8e2980b175443041580e09f756ca41d88c97de5bb9ce` |
| Packed Program | `cf518d2016db13ce2ff22354e8d8f062a73a186f006faf14f7775b586bc3f5c6` |

All 328 game TUs compile with zero errors and the same 1,477 existing warnings;
the per-address compiler gate passes. ABI/export gates report zero errors and
warnings. Snapshot reimport reproduces the exact Program fingerprint.
Raw offsets remain 1,103, raw indirect calls 459, typed vtable slots 3,192;
undefined occurrences decrease from 14,541 to 14,536. Q-057–Q-059 stay accepted.

Live application: `.st-local/library-parameter-live.L2n6P8`; compiler control:
`.st-local/q066-live-game-compile`. The independently replayed publisher wrote
`recovery/ST.exe/libraries/OURLIB/SAPP/accepted_declaration_epoch.json`, status
`accepted_parameter_transition`, retaining the previous return capsule and
frozen debt byte-for-byte. Library view/breakpoint consumers now use
`st_library_epoch_chain.py`; their ordinary projection gates remain separate
from game and provider acceptance. Lazy library-only imports must not change
the game producer/cache.

Q-066/Q-067 remain open. The passed coupled control reduces the original SAPP
selection from eight compiler errors to six; its complete 32-body library caller
control is 108 -> 104 errors / 74 -> 74 warnings. No caller may be dropped from
later acceptance because it lies outside the selected 26 SAPP members.
The fresh ordinary SAPP replay confirms six errors / 64 warnings, with 22/26
TUs passing. Plain storage views retain 29 errors / 64 warnings; the raw
reference has 63 errors / 46 warnings. These are intentionally different
projection layers, not competing baselines.
An initial normal boundary replay incorrectly dropped three corresponding-word
review roots when the accepted neutral parameters made their adapters disappear.
`st_library_epoch_obligations.py` now retains them from the validated immutable
declaration history, reattaches exact current machine anchors and expands their
callers again. No adapter is reinserted into C++ and no public ABI is inferred.
Missing/ambiguous markup remains an explicit machine-only frontier.
The fresh confirming boundary replay retains all 11 representation obligations
(three from epoch history), 324 inspected functions, 18 relevant targets and
474 exact direct callsites, with zero missing recorded callers. The 716 Python
tests and Java neutral/export/image-anchor contracts pass. Game source reuse
still verifies the exact 339-file inventory and unchanged `d990d98e...` manifest.
The output-effect report preserves explicit `origin`/`proof_id` columns as well;
it reports six diagnostics and eleven representation obligations without
guessing their provenance from an identifier prefix.

GitHub CI now builds the pinned Compose environment before that same tooling
entry; it no longer runs Java contracts on a host with no Ghidra installation.
The local container command passes. A clean-image rebuild was cancelled when
host free space fell below 1 GiB; its temporary build layer was released.
No successful clean-image or remote Actions run is claimed. Do not rebuild
another full image on this nearly full host without an adequate disk preflight.
The remaining SAPP families are return-domain errors (`006E3DD0`, `006E4650`),
the two void/callable diagnostics in `006E4FC0`, and two `DArrayTy.data`/message
assignments in `006E5D90`. Existing return/frontier and virtual-tail audits
record the missing machine proofs; do not duplicate them or convert physical
`void *` slots into callable types from the compiler alone.

Next: finish these bounded machine obligations, then a real Windows/x86
provider build. Microsoft CRT/STL/SDK license authorization is still required;
the SDK-free COFF fixture is not a recovered-library archive. Do not reopen
general recovery or claim Q-066 closed from this parameter step.

Machine-local cleanup reclaimed roughly 4 GiB of expanded/duplicate task data.
Verified archives and byte inventories remain under ignored `.st-local/archives/`;
retired clone databases and selected expanded controls must be restored before
reuse. The complete v3 predecessor archive remains available. Two incomplete
predecessor archives were removed as superseded attempts, retaining diagnostic
records. Host free space remains low; preflight another control or SDK install.

## Historical checkpoints (not the current state)

The reverse-chronological notes below retain earlier evidence and experiments.
Their hashes, pending steps and test/error counts are historical; the accepted
state and next work above take precedence.

Guarded live promotion initially required separate persistence approval before
Ghidra could launch. Subsequent user authorization and actual acceptance are
recorded above; the clone guard and rollback-only contract were not bypassed.

New entries: `STLibraryParameterLiveApplier`, `st_library_parameter_live.py`,
`st_library_parameter_epoch.py`, `st_library_epoch_chain.py`, and runner commands
`library-parameter-apply` / `library-parameter-accept`. The clone/live entries
share the fresh rollback, exact ABI and fingerprint checks but have distinct
project guards and schemas. The new shared implementation passed another
saved/reopened clone test at `.st-local/library-parameter-apply-trial.dwVSDU`.
138 Java sources compile, 121 scripts / 17 helpers load, and 704 tests pass.
Logs use the `.st-local/q066-live-parameter-` prefix.

A read-only live-promotion preparation passed under
`.st-local/q066-live-promotion-ready`: `promotion.tsv` binds 329 files and the
exact `c4cb73...` -> `77d722...` candidate. Its historical replay and native
command succeeded (`.st-local/q066-live-promotion-preflight.log`). A real
`-readOnly` invocation of the live entry on clone `dwVSDU` refused that wrong
project before creating output, with byte-identical clone files afterwards;
see `.st-local/q066-live-wrong-project.log`. These are not live application.
At that prerequisite checkpoint the declaration-chain reader was deliberately
not yet wired into `st_library_views.py` / `st_library_breakpoints.py`, to
keep their exact predecessor raw bindings valid for the fresh Java trial.
After approval, live apply/save/reopen must precede ordinary accepted export,
source/compile and snapshot verification/publication. Publish the composed
capsule before switching those consumers; rebuild their normal projections and
gates afterwards. The old return capsule/frozen debt must remain byte-identical.

Acceptance-chain evidence preservation now passes a complete independent
historical replay. `st_library_parameter_history.py` retains the actual verifier
and 107,725 input files / 36,044 directories in a deterministic ~131 MiB archive.
The first two real replays correctly refused omitted raw-read inputs (snapshot
metadata and a preflight semantic fingerprint); capture now observes actual
file reads, not just the shared verification cache. All 694 container contracts
pass. The accepted Program/corpus/source are unchanged.

Archive: `.st-local/q066-pointer-cell-history-v3.tar.gz`, SHA-256
`955dc8649a4552072fdddf6207e45fbd13a865065bb59579122f2084a46e32fd`.
Result: `.st-local/q066-pointer-cell-history-replay-v3/replay.json`, status
`historical_saved_clone_verified`; the native command returned zero. Its retained
predecessor capsule is `5ec56a001928ce0ded92156ef0ab920581abecccb4594dc83b6763c803f2b2fa`.
Temporary unpacked files are removed; the complete archive and logs remain.
Replay runs the archived verifier in a relocated container-local checkout,
without invoking Ghidra or a compiler and without changing old producer hashes.
Use it to preserve/reprove predecessor controls after the current readers or
Program change. This historical result itself grants neither live promotion
nor composed acceptance; neither flag is true in the retained report.

The exact parameter candidate has now been committed, saved and reopened in
the dedicated temporary Ghidra project
`proj/parameter-trials/library-parameter-apply-trial.bKMter/candidate.gpr`.
Reports/promotion are under `.st-local/library-parameter-apply-trial.bKMter`.
The new rollback probe exactly reproduces trial manifest
`5a4766c877e01392afb44f42e948714b6c2a7c4ad7583c240a90217db0e34636`;
both persistent fingerprints and the reopened Program equal
`77d722c3f1d85de8f22db8430dea7d0c111c26da6de8aceb7595b90e9c431de2`.
The repeated ABI gate is unchanged, with zero errors/warnings. A real read-only
attempt on the authoritative project is refused before any output/mutation,
and its complete project-file hash remains unchanged. All 137 Java sources
compile, 120 scripts / 17 helpers load, and 685 container contracts pass.

`library-parameter-apply-trial` and `st_library_parameter_promotion.py` support
**clone-only** promotion. They bind all source/compiler/proof files and tools,
check the actual Ghidra project locator, rerun the full rollback probe, repeat
the ABI gate and require exact whole-Program equality before commit and after
reopen. They do not accept the library ABI/provider or authorize live mutation.
The canonical Program/corpus/source/GZF are still unchanged. The separate live
and composed-epoch paths described above still need explicit authorization and
actual publication. Do not bypass the clone guard, overwrite the return-only capsule,
replace a project database, or rehash old acceptance artifacts.

The complete pointer-cell source control now has a real result in
`.st-local/library-parameter-source-trial.w8dkD0`. Both 328-TU game trees have
zero errors and 1,711 warnings under the trial compiler's stricter writable-
string warning policy; before/after diagnostics are nonincreasing per address.
The accepted ordinary game audit still has 1,477 warnings: these are different
compiler flag controls, not 234 new candidate warnings.

The first affected-library stage stopped because it read only the original
selection's machine facts while receiving High/INT3 evidence for all 54
inspected functions. The corrected input projection uses the complete verified
shared-boundary machine surface and overlays only exact phase declarations
from the all-Program trial ABI dump. No machine bytes, ownership, physical
types, reference manifest or mutation selection change.

The downstream compiler was resumed without another export or game compile.
Its continuation retains the old tools tree at
`.st-local/q066-parameter-compiler-baseline/tools`, permits a change only to the
previously unsuccessful library compiler consumer, and replays every other
source/machine/phase/control binding unchanged. Existing receipts and reports
are not rehashed or rewritten as a new acceptance state. The 32 affected
library TUs have **108 -> 104 errors, 74 -> 74 warnings**, with no per-address
diagnostic/readability growth. The original 26 SAPP bodies reproduce their
frozen eight-error baseline and the candidate reduces it to six. Extra callers
account for 100 -> 98 errors; they must not be omitted from later acceptance.
Four diagnostic repairs occur at `006B7190`, `006E53A0`, `006E5970`, `006E5C70`.

This is compiler-control success for candidate `77d722...`, **not persistent
application, public ABI/provider acceptance or Q-066 closure**. The accepted
Program/corpus/source remain `c4cb73...` / `9aff001...` / `2bf6da7...`.
Use `st_library_parameter_control.py` to reverify completed controls without
Ghidra/source generation/recompilation. The next engineering step is exact
guarded parameter promotion plus a composed accepted-epoch contract, not a
return-only capsule overwrite. Remaining candidate library errors classify as
51 undeclared identifiers, 27 assignments, 22 missing members, two call
arguments and the two void/callable errors. Preserve the full caller queue.

The recursive lookup `006E4540` / wrapper `006E45A0` remains a separate return
candidate: inspect the existing `st_x86_return_roles.py` induction proof rather
than implementing a duplicate. Its machine code has full-EAX zero, a returned
ECX value independently used as a memory base, and a self-call forwarding
term. That is a discovery lead, not a new pointer return or termination claim.

The final independent control replay and all 679 container contracts pass.
The main source writer, accepted Program and generated canonical trees were
not changed by this compiler-consumer correction.

Q-066 now has a narrower, machine-role-derived parameter preflight: only the
two `address_of_pointer_storage` arguments with complete offset-zero dword
accesses are selected. Their node-address partners remain `deferred_domain`,
with all proofs and callers retained. The 54-function experiment changes the
first parameter of `006B98C0` and `006B9910` to `void *`, changes no locals,
and passes declaration/type/ABI/anchor/readability checks. Candidate
`77d722c3f1d85de8f22db8430dea7d0c111c26da6de8aceb7595b90e9c431de2`
is **not** the accepted Program. Both full trial exports and the ABI fixture
gate also pass, with exact semantic rollback; no compiler acceptance yet.

`library-parameter-source-trial` reuses the full corpus/SSA capture and game
compiler controls without synthesizing private-local proofs. All 136 Java
sources compile and 119 scripts / 17 helpers load in Ghidra. The 661 Python
contracts pass. Its first verifier incorrectly re-reserved disk space for
already-created corpora; resource reservation is now execution-preflight-only,
with a replay regression test. That stopped experiment has no compiler result.

A separate baseline prerequisite was exposed: the current exporter folds
previously published loops in 15 functions into `memset` / `memmove`;
`004AD790` / `005B7540` were the first two noticed, not the complete delta.
The unchanged-Program trial-before corpus therefore no longer reproduces the
old accepted source payload. Refresh/accept the canonical corpus and complete
game source/compiler controls before replaying the parameter experiment; do
not rehash the old trial as accepted. Only `corpus-export`, not general recovery
or parameter application, is needed for that presentation refresh. The actual
refresh and confirming export pass with unchanged Program `c4cb73...` and
corpus `9aff001cb9de74f730baa1de2dc199799a7cf79ca4a8f0cfc99fab4008f8b8d4`.
The confirming receipt has zero errors/warnings. Eight generated game TUs
change; all 328 TUs compile with zero errors and the same 1,477 warnings, and
the per-address compiler gate plus accepted-return epoch replay pass. Current
game source manifest is
`2bf6da7ec5f184f623b5f5467f5ed982ac20251a5fa18d55d4f38b4b275539d2`.
Dependent linker/library replay passes, retaining eight SAPP errors and eleven
representation obligations. Snapshot verification retains Program `c4cb73...`
and packed SHA `d9af9acb...`; no new GZF is required for this text-only refresh.
The old/new library renderer reproduces all 40 payloads across 26 TUs exactly
on one current sealed input; only its producer identity differs.

The 54-function boundary contains 22 game and **32 library bodies**, including
six outside the original 26-member SAPP selection (one SAPP, two DDX, three
SND). They need separate complete library compiler controls. Use each genuine
trial phase's corpus/receipt for current declarations; the accepted pre-change
function JSON cannot supply the after parameter signatures. Never relabel the
original reference manifest as a 32-member export, silently widen mutation
scope, or claim the whole-game compiler covers excluded library bodies.
This is now implemented as a deterministic affected-coverage ledger and
`st_library_parameter_compile.py`, automatically following the parameter-only
full game control. Its input-only adapter keeps each original owner and both
genuine phase receipts; the existing source writer remains the sole C++ writer.
It checks every library TU and the original selection's frozen diagnostic
multiset separately. The completed real 32-TU result is recorded above.
The renewed pointer-cell preflight is
`.st-local/library-parameter-trial.heaJnG`, with trial manifest
`5a4766c877e01392afb44f42e948714b6c2a7c4ad7583c240a90217db0e34636`.
It again changes only two parameters, retains all 54 functions and passes
structural/ABI/readability controls with exact rollback. Use this current
preflight, not `.sZY3pz`, for the next `library-parameter-source-trial`.
The preceding checkpoint passed all 671 container contracts. The full
source/library comparison now passes as recorded above; persistent parameter
application remains open and Q-066/Q-067 are not complete.

Two completed expanded trials were archived and byte-compared before cleanup:
`.st-local/archives/library-private-source-trial.39u8Pq.tar.gz` and
`.st-local/archives/library-parameter-source-trial.x7kzHW.tar.gz`.
Restore their trees explicitly before reusing their diagnostic evidence.

Game/library source-producer separation is implemented. The game facade now
loads its library adapter only in the explicit library mode or compatibility
lookup. The game producer binds 16 files; library projections retain their
complete 42-file facade closure. Shared imports are never filtered. The real
accepted tree remains reusable after an isolated library-leaf edit, while an
isolated shared-helper edit correctly refuses reuse. This prevents unrelated
library work from invalidating game generation and the existing object probe.

The one-time migration reproduces all 339 game payloads/audit facts exactly;
only producer identities change. Source manifest is now
`35b0ea5fa1d7aec0d9c73b0bb39122a46a862bc33ef1f8b2895ecc5632eacdf6`.
All 328 TUs compile with zero errors and the same 1,477 warnings; the complete
per-address compiler gate and all 652 Python contracts pass. Program/corpus
state is unchanged. The mode-isolation tests do not license skipping a control
when its actual source, shared implementation or input binding changes.
The complete accepted-epoch, linker inventory and SAPP scope/reference/views/
breakpoints/boundary/virtual-tail/output replay also passes. Library debt is
unchanged at eight errors and eleven separate representation obligations;
the Program and packed checkpoint retain their accepted hashes. This is an
accepted tooling checkpoint, not Q-066 or Windows-provider completion.

The corresponding signed/unsigned scalar-cell layer now closes three SAPP
diagnostics in `006E3DD0`: member-address assignment at `006E3EBF` and exact
call operands at `006E3EC6` / `006E3FC1`. It retains all public types and the
local declaration. The leaf consumers independently access only the input
cell's offset-zero dword; no cell-root arithmetic, escaping word or unknown
call is admitted. C++17 corresponding-type aliasing supplies the legal
representation view, not a recovered pointer or node type. Pointer-cell
(`void **`/`Node **`) conversions are explicitly outside this rule.

The neutral stack-address argument layer now repairs call `006E5E3D` without
changing its `undefined4` public parameter. The exact LEA/PUSH/High/markup root
and independently proved 32-byte carrier agree; callee dword-slot reads and
all normal-return cleanup paths match the current fixed stack representation.
`STLibraryStackAddressWord` copies pointer bits, not buffer contents. Concrete,
protected, adjusted and wider-pointer inputs refuse the adapter. The remaining
public parameter and downstream callback domains stay explicit review debt.

The terminal output-word adapter is now present in both quarantined library
projections at calls `006E3E49` and `006E5A06`. Exact leaf/wrapper ordering,
CALL/High/markup and unprotected stack-cell evidence permit a private word and
guarded representation copy-back; no public parameter or whole-local type is
changed. Real ILP32 tests cover success, failure, null, earlier aliases and
exactly-once evaluation. The index output remains refused because observable
work follows its store. SAPP is at **8 errors / 64 warnings, 20/26 passing
TUs**; plain views retain 31 errors / 64 warnings. Both compiler gates pass.
The remaining debt is two call-boundary and six value-domain diagnostics.
Complete boundary/virtual/output replay and accepted-epoch revalidation pass.
The ledger retains five prior store repairs, two exact output repairs, one
stack-address argument repair and three corresponding-word views without
changing a frozen baseline. The former
surviving carrier-extent diagnostic is now explained by that exact argument
proof; its original text and extent remain in the historical control. Repaired
representation views retain eleven separate address-stable ABI/lifetime
obligations alongside the eight compiler diagnostics.
The read-only boundary scope covers 324 functions, 18 relevant targets and no
missing recorded callers; export membership stays at 26. Both root word-output
proofs, six forwarded cells, seven guarded reloads and all eleven call/escape
frontiers survive the confirming replay. Q-066/Q-067 remain open; no Windows
archive or further Program mutation is accepted.

The game-source writer has a mapping-validated lexical global-name index and
an eight-entry exact-text `code_mask` cache. All 339 generated game payloads
and audit facts remain byte-equivalent; only producer metadata changes. Current
source manifest at that checkpoint:
`bac426ae1b7447152a6bdb685a0e7885aca5f447763d6abae2fc5638e1e3f38c`.
All 328 game TUs compile with zero errors and the same 1,477 existing warnings;
the per-address compiler gate passes. All 646 Python contracts pass, including
optimized real ILP32 corresponding-type alias tests, address-representation
and negative controls; no Java source changed.
Program, corpus and packed-snapshot identities are unchanged. Keep the original
frozen compiler controls; never replace their hashes with the improved output.

Next bounded work: the shared link-cell helper contracts and their remaining
pointer-cell consumers must be handled together, not by widening the signed
word adapter. The producer-dependency bottleneck is addressed above. The private
register-lifetime callback lead still crosses static CRT code: the recorded
`006C8E20` target calls `0072EA90`, whose complete normal-return frame proof is
currently refused at its INT3/CFG boundary and subsequent callees. The error
branch also crosses `006A5E40`/longjmp. Recorded callback-table witnesses or a
calling-convention label cannot discharge these preservation obligations.

The output-cell layer now proves two exact four-byte write-only outputs in
`006E3450`, six one-to-one forwarded cells and 18 caller argument witnesses
(eight stack addresses, six forwarded stack words, two nulls, two unresolved).
Both root outputs are fully written on exact EAX bits `0x00000000` **only when
their respective argument is non-null**; both `0xfffffffc` paths retain the
old caller value. The proof independently isolates the callee frame and never
equates the two heap reloads across the other output store. Fixed disjoint
EBP/ESP initialization no longer blocks the two first-call stack witnesses in
`006E56B0`; arbitrary/overlapping/unknown writes still refuse. No parameter,
output pointee or Program mutation is accepted and SAPP still has 14 errors.
Next close guarded caller consumption and output lifetime/alias obligations,
not a blanket `undefined4 *` -> `void *` promotion. Existing known-width
boundaries, compiler debt and rejected private-parameter trials stay protected.
All 607 tests and Java neutral contracts pass; publication and independent
replay agree. All prior output-effect tables remain byte-identical. The accepted
339-file game tree passes its receipt/producer/input/content reuse check;
Program, corpus, source manifest and packed snapshot remain unchanged.

The current virtual-tail audit also records 17 independently proved volatile
entry kills. The reusable prefix rule now crosses only fixed stack adjustments
and another full register's self-zero; saved/forwarded values and unknown flow
still refuse. Both delegated targets kill EAX/EDX before use, while ECX enters
the receiver spill. These facts do not establish a complete prototype or
discharge nonvolatile-state/return obligations. All 597 tests pass, ordinary
output-effect replay is unchanged (8/12 closed slices, six call frontiers),
and SAPP still has 14 errors. No Program or accepted source change occurred.

The current bounded virtual-tail follow-up inspects 11 exact terminal table
targets and independently proves eight resumable INT3 continuations. Both
delegated functions (`0056C750`, `006E36E0`) now have machine-proved zero-byte
RET cleanup on both reachable return sites. Keep the old raw-CFG refusal in
`raw_cleanup`; it was not a zero-argument proof. This adds no Program/type/source
mutation, no `void` return claim and no library body selection. The real
Ghidra provider runs `STLibraryContinuationAudit`, and independent verification
replays the exact raw-pcode/High-CFG/token proofs. All 596 tests / 134 Java
sources pass. Game source/receipt bindings still match all 339 accepted files.
SAPP remains at 14 errors; Q-066 and Q-067 are not complete.

Next: use these cleanup facts as only one prerequisite for the exact physical
dispatch input/receiver and full return-consumption proof. The two diagnostics
in `006E4FC0` refer to the same slot-8 expression, not two separate calls; its
later slot-16 call is already callable. Do not infer `void` from a discarded
result or turn this read-only target inspection into library mutation scope.

Compiler audits now reject incomparable baseline schema/compiler/error-limit/
warning-policy settings before compiling the first TU, and repeat the same
guard at the final per-address comparison. The real incompatible invocation
refused in 00:00:00. The accepted game source has only producer-identity changes
in its three metadata files: all 339 payloads pass source equivalence, 328/328
TUs pass with zero errors and the same 1,477 existing warnings. The new source
manifest is `8cfdc63897bf450ebf8bae10d78e3eb4dbcd0b39808a76df379d9cfbdc1fe9c7`.
All 592 tests and Java neutral contracts pass.

The return-epoch publisher initially refused replay after the already accepted
five pointer-word STORE improvements. It now accounts for each exact resolved
historical diagnostic through the independently replayed STORE proof and unique
helper statement, retaining every frozen file. The five explicit
`compiler_control_storage_transitions` are separate from the one surviving
carrier-extent transition and do not authorize any ABI change. Baselines must
not be reset to work around an improved projection. Program/corpus/packed
snapshot semantics are unchanged; ordinary library writers rebind their own
reports. See `docs/library-accepted-epochs.md`.

The composed call-domain replay now closes **8/12** lookup-result slices (the
standalone control remains 6/12). One whole child-walker stack-parameter domain
and six exact call crossings are proved. Six call frontiers remain across four
callers, including three newly reached downstream calls in `006E4960`.
The unused volatile EAX entering the exception helper is independently killed
at its exact pre-use definition; that does not prove the helper's return or
exception semantics. No return/pointee/Program mutation is authorized by these
reports, and SAPP remains at 14 errors. Do not delete the standalone frontiers.

The reusable `st_x86_pointer_calls.py` composes fresh frame, register-input and
whole stack-word contracts. Its shared slice callback is opt-in; the existing
default result/parameter slices are unchanged. Eight new negative/positive
tests plus the extension-refusal controls bring the Docker suite to 588, with all Java contracts passed. A complete
fresh game source generation is byte-identical in all 339 files **including
the source manifest**: the current source producer does not import these
analysis modules. No producer/epoch rebind or packed snapshot change is needed.
Use actual transitive dependency inspection, not a guess that every shared
x86 helper belongs to the source writer.
Fresh warning-inclusive compilation uses the same unlimited-error configuration
as its retained predecessor: 328/328 pass, zero errors, the same 1,477 warnings,
and complete per-address diagnostic nonincrease. The earlier mismatched audit
invocation was rejected, not accepted by replacing its baseline.

The next bounded step is the six composed frontiers, not the retired early
stops: exact slot `0x20` in `006E3DD0`; slot `0x18` plus DArray helper calls in
`006E4960`; and the two calls of `006E4BB0`, whose private output buffer reaches
a computed callback. None may borrow ABI proof from a generic or protected
Listing declaration. Ordinary library return promotion still needs complete
caller-use coverage and an explicit composed accepted-transition protocol.

The new `entry_register_contracts.tsv` independently proves 12 no-use-before-
definition facts: EAX/EBX/ESI/EDI for each of the three frame-proved functions.
It rejects semantic reads through saved stack words, including byte/word
subspans, outgoing saved-word arguments and partial EAX lifetime kills.
Matching POP restoration revives the original input; a post-restore read cannot
be hidden behind an earlier full-register overwrite.
The next bounded step is to compose these proofs with exact forwarded stack
argument domains in the returned-pointer slice. Do not simply clear a call
frontier from its saved-register proof. No Program/source or SAPP debt change
has been accepted by this inspection layer.

The output-effect audit now independently proves balanced saved-register frames
for the recursive pointer root, its wrapper and child walker (`006E4540`,
`006E45A0`, `006E45C0`). Three of seven call-boundary rows have that sub-obligation
closed, but every original argument/domain frontier remains explicit. No return
ABI or local type was applied, and SAPP still has 14 errors. Unknown calls,
private-frame escapes, wrong cleanup and partial saved-word corruption refuse
the new rule. Full publication/replay and all 572 tests / Java contracts pass;
the accepted 339-file game source is unchanged. See `docs/library-output-effects.md`.

The read-only `library-virtual-tails` follow-up now binds the physical SAPP
callable frontier: 14 actual image cells in two tables, 123 inspected functions,
one exact receiver-preserving bridge and two independently validated alias
chains. It distinguishes raw direct-JMP p-code from a Listing CALL_RETURN
override. Both delegated target CFGs still require INT3-aware return validation,
and runtime receiver-table provenance remains open. No prototype, game source,
Program or compiler-debt count changed. Two independent headless captures have
identical full manifests; all 562 tests and Java contracts pass. See
`docs/library-virtual-tails.md`.

The exact neutral pointer-word store layer now passes the SAPP reference and
resumable-breakpoint compiler gates: **20/26 TUs compile, 14 errors and 64
warnings remain**, down from 18/26 and 19 errors. Five independent CALL-to-MOV
proofs cover existing `undefined4` members in `006E3510` and `006E41D0`.
`STLibraryStoreWord` preserves four representation bytes without assigning a
public pointer field, pointee or allocator ABI. Raw C and Program state remain
unchanged; owner-layout and producer-ABI review is explicitly retained.

The preceding word-store checkpoint's game source manifest was
`37700d21e8e3cc3ee635ed715ba378b6ddb5884e075e01f791c1955815696a39`.
All 339 payload files / 5,035 bodies / 328 TUs are byte-equivalent to the prior
accepted source; only producer metadata changed. Fresh independent compilation
has zero errors and the same 1,477 existing warnings, with complete per-address
diagnostic nonincrease. The return-only epoch was independently recaptured from
its original trial/application controls; no baseline hashes or counts were
edited. Its guard now depends on neutral artifact inventories, not source-view
writers. Every historical adapter must still reproduce exactly; new discoveries
are excluded from historical controls and pass their own ordinary gates.

Q-066 remains open, and no recovered Windows `.lib` is accepted. The private
transport experiments below remain rejected; the five storage views do not
rescue or authorize their coupled Program mutations. Their 19-error figures
describe the earlier checkpoint, not the current 14-error SAPP projection.
The current diagnostic-rooted boundary shrinks to 143 functions / 37,060
instructions with no missing recorded callers. This is generated inspection
scope reduction, not lost Program bodies; the frozen 19-row semantic review
queue still retains the owner/producer obligations behind the five views.
The final Docker tooling replay passes all 552 tests, including actual ILP32
positive/negative word-copy controls and the Java contract suite.

The new image-rooted transport proof is still **refused for persistence**, not
an accepted repair. It derives eleven exact neutral dword fields in the
48-byte private prefix of `00672F00`, without a public type or semantic names.
Actual rollback probes reject the vanished normalized image COPY, synthetic
non-register HighSymbol, non-replayable early dynamic hash and finally an
unknown indirect callback at `00672F17` on the machine-register lifetime.
Never bypass these refusals or count a surviving variable name as a typed
attachment. Every trial restores the accepted `c4cb73b9...` Program; SAPP still
has 19 errors / 64 warnings and no recovered Windows `.lib` is accepted.

`library-trial-frontier` now also writes `word-forwarders/`: a deterministic
review-only machine proof plus complete caller transport queue. The fresh
1,763-function read-only capture finds the nullable unchanged-word wrapper
`006A5E90 -> 00405D8A -> 006A4950`. All 140 recorded callsites are inspected;
119 argument origins remain unresolved, 21 are incoming-stack transports.
The wrapper itself never dereferences its propagated `short *`. This identifies
the likely over-specific boundary, but the forwarder proof deliberately does
not claim a pointer domain, replace its parameter or infer its return. Next
investigate an independent downstream domain proof or a strictly bounded
per-use view; do not add a type merely to satisfy the compiler.

The current coupled trial covers 54 functions: 23 game bodies, 26 SAPP bodies,
two DDX bodies and three SND bodies. All affected library bodies, not just SAPP,
need compiler controls before any shared-helper persistence. Older ignored
controls were recoverably archived with payload hashes because of low local
disk space; consult `.st-local/archives/README.md` on this checkout, not paths
from another machine. No original binary or accepted tree was removed.


The combined private-prefix **full export** now passes the ordinary hard
export/ABI gates, but remains rejected on presentation review. `0054EEE0`
loses a bulk-copy fold, `00672F00` inherits a neighboring `short *` cleanup
view, and total undefined occurrences grow 14,577 → 14,582. The run was stopped
during before-source rendering; no completed game/compiler/library acceptance
follows. The accepted Program/project bytes and all tracked projections remain
unchanged. See `docs/library-private-prefixes.md` for the exact candidate and
experimental corpus identities.

`library-private-prefix-source-trial` is now the complete isolated game-control
entry. Shared `STLibraryCorpusControl` handles real corpus copies and finally
guards/seals. An early presentation gate rejects undefined-count growth and
per-address normalized bulk-copy loss before expensive source generation.
The exporter pointer-step parser now recognizes exact integer-address byte
advances and checks direct increments in declared element units, with complete
copy/zero-loop integration tests. The remaining private image-rooted transport
view needs independent proof/attachment before another coupled trial. Do not
repeat the unchanged rejected candidate or treat tooling tests as a library
build. SAPP remains 19 errors / 64 warnings; no recovered `.lib` is accepted.

The new rollback-only `library-private-prefix-trial` closes the two local-view
defects in a bounded attachment probe: separate machine-derived recursive
prefixes for `006C1BA0` and `006C1F90`, three local anchors, no further public/global
type changes. Both exact fresh High families now render their offset-zero link
and signed dwords at `0x34`/`0x38` as fields. The whole-family offline proof,
existing declaration/type protection, semantic rollback and unchanged project
bytes pass. The trial candidate is
`d08204509a9a017b4fc649609d1b4b46b30a08ae87d23a1707a88d60374af756`,
not the accepted Program. Next: repeat the full shared source/compiler controls
with the coupled private candidate plus these prefix views. No accepted game,
SAPP compiler baseline, snapshot or library archive changes yet. Read
`docs/library-private-prefixes.md`; neither this probe nor the historical full
export refusal below is a persistence receipt.

The latest **full export** test rejects the coupled private candidate which
passed the narrower raw-source structural test below. Use
`library-private-source-trial` for the complete game control. Before retains
the accepted corpus; after refreshes 31 function records / 22 game bodies and
fails one hard per-address readability gate: `006C1BA0` and `006C1F90` each
gain one raw pointer offset. They are in the original 54-function trial, but
its raw readability metric did not recognize the new spelling. A neighboring
`006A5E90(short *)` declaration now dominates their list cursor and turns
four-byte accesses into short-scaled raw arithmetic. Do not weaken the gate
or persist the candidate. The exact accepted Program fingerprint and project
bytes are restored; no candidate C++ generation/compile acceptance occurred.
The existing SAPP 19-error baseline is unchanged.

`library-trial-frontier` derives a read-only inspection from the failed quality
delta, adjacent scalar-pointer declarations, recorded callers and bounded
outgoing/thunk edges. It preserves the original library selection and uses the
existing machine exporter; diagnostics and nominal types never become proof.
This is the next machine inspection, not a parameter applier. All negative
controls remain ignored. See `docs/library-parameter-trial.md` before replay.
Its actual read-only replay now covers 1,763 functions from five quality roots,
keeping the original 26 SAPP selections. All machine files and the deterministic
derived plan verify; Program/project bytes do not change. This larger caller
read scope does not license blanket propagation. The adjacent narrow wrapper
does no short-width access and only forwards the entry word through debug
allocation cleanup; a replacement still needs independent domain/prefix proof.

The coupled `library-private-parameter-trial` now passes its complete structural
and per-address readability control: four opaque entry parameters, three
byte-copy cursors, two word-cell traversal cursors and four independently proved
pointer-bearing stack words. All nine private locals survive fresh Ghidra
decompilation. Nothing is persisted; SAPP remains at 19 errors / 64 warnings.
This is explicitly NOT compiler/provider acceptance: shared game/library source
controls are the next obligation before exact persistent promotion.
Late dynamic hashes can attach only a name, and raw register definitions can
be normalized away. The private-word probe instead uses a unique normalized
LOAD hash before type recovery, then checks the actual final type/anchor.
The stack proof closes every address-only helper use, protects all neighboring
and concrete/manual locals, and proves nonalias outgoing stores. Two bounded
byte-remapped switches use complete selector/table bytes independently checked
against immutable Program memory; no override is installed. Recursive frame
proof proves only stack/EBP preservation, never a return type. Do not count
this as compiler/ABI acceptance or repeat a parameter-only pass.
See `docs/library-parameter-trial.md` for the runnable command and restrictions.

The calling-convention checkpoint is committed as `ab884edbde`.
The subsequent opaque `void *` parameter-only trial also fails readability,
and no Program change was retained. Public `void **` hypotheses are now
explicitly refused by both trial sides. The rejected neutral control separates
three next obligations: helper-private word-cell cursors (`006B9910`), exact
four-byte address-only stack cells (`006E3DD0`, `006E53A0`, `006E5970`,
`006E5C70`), and byte-copy cursors from paired REP instructions (`0054EB20`).
Do not repeat parameter-only promotion or relax the gate; a coupled private-
local proof and fresh Ghidra attachment are required. Full details are in
`docs/library-parameter-trial.md`; SAPP still has 19 errors.

The active request is to complete Q-066 and then build the internal libraries
required by the recorded startup closure (Q-067), committing each meaningful
accepted step with ordinary timestamps. That closure currently selects 176
DKW/Ourlib bodies across 26 families. CRT/platform providers remain separate;
no arbitrary stubs, source casts or manually authored game types are allowed.
Q-057–Q-059 stay accepted. The outgoing-effect proof layer is documented in
`docs/library-output-effects.md`; it grants no automatic mutation by itself.

The shared-helper parameter trial is available as `library-parameter-trial`.
It inspects 36 incoming words and stages four hypotheses across two helpers,
47 callsites and 54 functions. The candidate is **rejected**, not applied:
public `void **` propagation contaminates the count/payload tail in `0054EB20`,
and `006B9910` gains generic locals. All changes roll back, including the
semantic Program fingerprint; the 19 SAPP compiler errors remain open.
Do not repeat blanket pointer-depth conversion or relax the gate. Next: prove
private exact link-slot/prefix views with neutral incoming node boundaries,
then full shared game/library source controls. Read
`docs/library-parameter-trial.md`; no parameter applier/promotion exists yet.

The first persistent Q-066 return repair is accepted: the exact rollback-tested
`006E3A70` full-EAX return is now `/uint`, without parameter, local, physical
type or ownership changes. The authoritative Program and published packed
checkpoint have semantic fingerprint
`c4cb73b9e7eb4f9456c4aaa2f2a5d83740c050050ae22cc5bb2332da0f8b5c14`.
The game corpus manifest remains
`f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`;
the current regenerated source manifest is
`039372cd86cee3692fcf3c0268b242f9aba18b25d7a193b5dae06b492f928a72`.
After the return-only repair, source assembly restores 1,165 omitted
`__stdcall` definition attributes and their declarations, plus one omitted
cdecl declaration. The convention-only delta gate allows no other body,
type, cast or audit changes. The preceding source manifest was
`a136f8a4c930a4048281da6d5d2531d81e270462d3678947e6dbfcd50b1df494`.
All 328 TUs retain zero errors and the existing 1,477 warnings with per-address
nonincrease. Native COFF controls prove that a syntax-valid missing-stdcall
variant changes decoration/RET cleanup and is rejected. This is an ABI
transport repair, not new Program inference or Q-066 closure.
See `docs/source-abi-transport.md`: 105 unsized callee-cleaned varargs boundaries
and 405 unknown Listing conventions remain explicit review (656 declaration/
definition rows), not accepted native ABIs. The 19 SAPP errors remain open.
An explicit warning-inclusive control corrects earlier misleading reports:
both the exact predecessor tree and this candidate have 1,477 warnings, with
byte-identical diagnostic lists. The default audit had omitted warnings from
its report. There are zero errors and zero new warnings, not zero total
warnings. This observation does not reopen accepted recovery or license casts.
The current linker/library audits and all three SAPP projections have been
rebuilt and verified. `return_trial_audit/` remains the historical predecessor
test record; `accepted_return_epoch.json` records its actual accepted return
transition without changing either frozen compiler baseline. The current
projection remains 18/26 TUs, 19 errors and 64 warnings, not a built library.
See `docs/library-accepted-epochs.md` for guarded revalidation. The source
consumer guard is separate from trial/planner orchestration, so changing those
read-only tools no longer invalidates the game generator identity.

Read-only caller planning now reaches a fixed point: 324 inspected functions,
18 relevant targets, five exact forwarding wrappers and 474 direct callsites.
The previously missing `00581BF0` caller is included; output effects now have
86 argument witnesses and no missing recorded callers. The current public
tooling suite passes 396 tests.
The wrapper proof rejects a computed call even if it has one known reference;
the memory-effect proof rejects later EBP resets and reentered prologues.
That tooling-only checkpoint kept source payloads byte-equivalent. The later
calling-convention checkpoint intentionally changes only the exact attributes
listed above; compiler error and per-address warning nonincrease controls pass.
The fresh return-only confirming analyzer independently revalidates the
accepted `006E3A70` repair and produces zero new return proposals. This does
not close the remaining Q-066 output/layout/lifetime obligations.

The return-role layer recognizes callee-cleaned forwarding only from a
closed unanimous `RET n` matching the exact pushes, and rejects double cleanup.
`st_x86_return_roles.py` independently proves the recursive search
`006E4540` exits with a pointer/zero/unchanged self-call EAX domain; wrapper
`006E45A0` forwards it. Reports live in `output_effect_audit/return_roles.tsv`,
`return_paths.tsv` and `forwarded_return_roles.tsv`. Register definitions,
dereference uses and recursive calls have separate anchors; current nominal
types are never evidence. This is not a pointer-prototype proposal: concrete
pointee, complete caller consumption and exact protected/lifetime transitions
remain to be proved. All 19 SAPP compiler diagnostics therefore remain open.
The confirming constant-EAX analyzer still proposes no change. That read-only
checkpoint made no Program, game source, receipt or packed-snapshot change.

The latest Q-066 layer adds exact return-consumer slices and neutral stack views.
`return_consumers.tsv` covers 12 root/wrapper callsites: six closed register
slices and six with seven call-boundary frontiers, 12 first-level dword accesses
at offsets 0/4/8, and five exact argument/return forwarding rows. This does not
license assigning a current `AnonShape` or accepting a pointer-return ABI.
Use the exact outgoing callee/preservation frontiers as the next proof queue.

`st_library_stack_views.py` proves two 32-byte REP-STOS carriers (`006E5580`,
`006E5D90`) which High incorrectly renders as 16-byte arrays, and three scalar
locals which occupy the same bytes. The source-view rule widens the existing
neutral word carrier and emits exact contained stores; it preserves the zero
loop and call arguments. It does not install a Program array/message type.
See `docs/library-stack-storage.md` for complete rejection conditions.
The replay admits eight storage edits (35 total adapters) and keeps the same
19 errors/64 warnings in the final SAPP projection. The existing argument
error's `[4]` to `[8]` spelling change is retained and matched only through its
proved footprint and identical machine argument anchor. The frozen controls
are unchanged; no compiler error or ABI obligation is removed by that match.
Game equivalence covers all 339 files; only producer metadata changes.
The complete replay finishes successfully: zero confirming return proposals,
unchanged game compiler diagnostics, passed per-address library controls and
snapshot verification of the same Program. The 19 SAPP errors remain open.
The same-receiver slot-4 forwarding body behind App/STApp slot 8 remains a
separate open obligation. Q-067 is not started: Clang
can emit a header-free i386 COFF fixture. Its LLVM archive/link prerequisites
are now installed and checked by `windows-toolchain-check --coff-only`, with
deterministic real fixture `.obj`/`.lib`/PE32 outputs and ABI/negative-link
controls. These are not recovered library providers; Microsoft C++ headers,
CRT and SDK remain unconfigured. See `docs/windows-x86-toolchain.md`.
The native image/fixture checkpoint passes 410 tests, read-only Ghidra startup
and full game compiler/error/warning controls (328/328, zero errors, the same
1,477 warnings). The no-SDK full-profile command correctly fails. All accepted
Program/corpus/source payloads remain unchanged; no library ABI is accepted.

The following incoming-consumer audit adds three exact outgoing pointer-result
edges into two independent callee entry loads and six dword accesses. Reports
are `consumer_parameter*.tsv` in `output_effect_audit/`. Both callees retain
recursive/computed-call and restoration frontiers; later slot reloads are not
silently the same value. All earlier consumer reports and all 339 game source
payloads remain unchanged. The suite now has 405 passing tests. This read-only
proof checkpoint applies no signature and closes none of the 19 SAPP errors.
The active user goal is to continue through Q-066 and Q-067 until the actual
startup-required internal libraries are built, with ordinary-date commits for
accepted milestones. Audit success or an ELF archive is not goal completion.

The build-host choice is now explicit: native Linux tools in Docker must
cross-compile Windows/x86 binaries. Use the planned `clang-cl`/`lld-link`/
`llvm-lib` profile with pinned compatible Microsoft CRT/STL and Windows SDK,
initially `/MT`; do not wait for a Windows build machine or silently switch to
MinGW. Provisioning and ABI fixtures remain to be implemented. A modern MSVC
ABI/runtime profile is not drop-in VC6 compatibility. Wine is a separate,
later execution environment, not a build prerequisite. The user's existing
macOS community Whisky fork is a potential local runner and must remain
untouched. See the selected cross-build/runtime plan in
`docs/post-q059-build-runtime-port-roadmap.md`. This documentation decision
changes no Program, corpus, source or acceptance state.

### Historical tooling checkpoint

The completed tooling refactor is in `docs/tooling-refactor-roadmap.md`;
use `docs/tooling.md` as its short maintenance entry point. The first bounded
implementation fixes provider/helper discovery and complete process/log status,
adds command-local content-sealed artifact/proof reuse and transitive producer
identity, splits the sole Python source writer behind its stable facade,
extracts neutral Java machine/IO helpers plus a Program-epoch instruction index,
and introduces exact command/cache registries, child-process budgets and a
source-payload equivalence gate. Do not treat the remaining T-006–T-008 proof
engine/exporter/scheduler decomposition as permission to change evidence rules.
Q-066 and all accepted semantic fingerprints remain unchanged.

The checkpoint has completed its private-snapshot acceptance replay. All 123
Java sources compile; the real provider loads 111 scripts plus 12 helpers; 305
Python/negative-process tests pass; Prototype and DArray analyzer outputs are
exactly identical to the frozen implementations. The regenerated game tree is
payload-equivalent over 339 files and 328 TUs and compiles 328/328 with zero
errors. That default audit did not collect warnings. Its manifest is
`39aa75403027efe2f7f8b45ea4e0574e753baf8c304f1ff6c7ed945da42d3761`;
only transitive generator metadata differs from the prior accepted source
manifest. Snapshot verification still yields Program semantic fingerprint
`03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`.
The full SAPP projection/boundary/rollback-trial chain also passes with its
existing raw 5/26, view 7/26 and breakpoint 18/26 compiler baselines. This is
tooling equivalence, not Q-066 completion.

The second tooling checkpoint is complete from that exact accepted state.
Prototype propagation now uses an invocation-local dependency worklist: on the
same Program it rescanned 8,186 and reused 27,059 function contributions across
the seven propagation/cycle scans, while its five complete output files remained
byte-identical to the frozen implementation. `STExportFingerprint` is the first
pure semantic-cache composer extracted from `STDecompExport`; a real export
reused 10,407/10,407 function records and 5,035/5,035 quality entries and kept
corpus manifest
`f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`.
The ABI-refresh mode is the first schedule slice executed from a declarative
registry plan; dependency validation distinguishes ordinary inputs, explicit
external roots and previous-epoch feedback. Transactions, settling, mutation
counts and ABI barriers remain in `STRecoveryPipeline`. The consumed
`STBoatC::StopMove` ABI transition was removed after acceptance, and the current
accepted-refresh ABI gate has zero errors and zero warnings.

Real provider replay additionally found that a changed sibling Java source can
invalidate the running Ghidra source bundle before a lazy nested class is first
resolved. Pipeline/loader nested classes are pre-resolved, and enum-switch
dispatch is not used in the running pipeline because `javac` hides its lazy
switch table in an undeclared numeric `$1` class. The Java contract build rejects
that class and `script-load-audit` rechecks named runtime classes after all
sources load. `corpus-export` also no longer replaces the ignored analyzer cache
with an empty file merely because it emits no fresh analyzer stamps; retained
entries still require their ordinary semantic/source/dependency/artifact proof.

The confirming `abi-refresh` reached no semantic mutation. A following
`corpus-export` retained the four-entry analyzer cache byte-for-byte, reused the
complete function/quality corpus and passed ABI/export gates. Source generation
still produces 328 translation units, and all 328 compile without errors.
The default report omitted warnings; the later warning-inclusive controls
document 1,477 existing warnings. The provider audit loads 111 runnable scripts
and 14 helpers; the neutral
suite currently has 306 Python tests plus the complete Java-source contract
build. Snapshot verification still reproduces the accepted Program fingerprint.

One confirming run exposed a transient Ghidra database-save failure which
Ghidra 12.1.2 reported only in its log while returning process status zero. The
project remained readable and a subsequent save succeeded, but mutating recovery
and single-script runners now treat either headless save-failure spelling as a
hard command failure. Never accept a run from process status alone.

Unchanged game source regeneration now has a separate strict no-op gate.
`docker/run.sh source-tree` first verifies the passed receipt, current corpus
manifest, transitive source-generator digest, all bound input hashes, the exact
339-file inventory and every generated payload digest. Only then may it reuse
`src/ST.exe`; any mismatch runs the sole writer normally. Independent library
projections are excluded from this binding. The accepted tree reused in about
five seconds instead of repeating the observed 22-minute render, without
changing its source manifest or any payload.

Git LFS now also covers only `recovery/**/machine/pcode.tsv`, in addition to the
packed Ghidra checkpoint and recursive decompiler JSONL. Do not widen this to
all of `recovery/`, `decomp/` or `src/`: ordinary reports and generated source
are reviewable text and should retain normal Git diffs.

The first bounded post-recovery stage is now complete: Q-060 implements roadmap
steps 5–6, the receipt-bound linker inventory and recorded-edge PE startup
closure. Run `docker/run.sh link-surface`; read `docs/linker-surface.md` and
`recovery/ST.exe/link_surface/summary.json`. It did not change the accepted
Program, corpus, source tree, or Q-057–Q-059 acceptance. The closure has 2,948
identities including 427 excluded library bodies, with explicit open runtime
frontiers; no absent path is called dead code. The PE has 283 imports/16 DLLs,
including 35 nested FSGS imports missing from the older 248-entry projection.
The separate ELF32 object probe produces all 328 objects, retains 6,258
unresolved symbol spellings after cross-object resolution and 1,477 warnings.
This is discovery, not Windows ABI or runtime acceptance.

Q-061 now provides the bounded library-scope/evidence-trust audit:
`docker/run.sh library-scope LIBRARY_OURLIB_SAPP`. Read `docs/library-scope.md`.
It selects 26/39 SAPP members and inspects 85 additional boundary functions,
31,096 instructions, 831 types and 2,496 components without decompilation or
Program mutation. The shadow ledger has 1,485 rows (309 protected); 19 selected
signatures are USER_DEFINED, which is protection and not evidence. Full ABI/type
anchors remain quarantined; 33 complete-CFG RET-cleanup facts do not prove full
signatures. Direct computed frontiers number 24, transitive computed frontiers
78, with two dynamic-import and two unclaimed-code frontiers.

Q-062 adds `docker/run.sh library-reference LIBRARY_OURLIB_SAPP`; read
`docs/library-reference.md`. All 26 selected bodies now have independent raw C,
ASM and reference C++ under the named library roots. Five of 26 reference TUs
compile; the scoped debt audit records 68 errors and 46 writable-string warnings.
The error layers are 22 intrinsic, 18 image-symbol declaration, four pseudocode
piece, five layout-view, seven call-boundary and 12 value-domain diagnostics.
Seven members have complete CFG/RET-cleanup facts; 22 Listing/High signatures
differ textually. All ABIs remain quarantined. This is not a regression in the
accepted 328 game TUs, a library acceptance receipt or permission to propagate
legacy types. The reference-only generator performs identity/declaration
assembly, not boundary casts or inferred ABI repairs. These are the preserved
unadapted Q-062 figures, not the latest normalized view.

Q-063 adds `docker/run.sh library-views LIBRARY_OURLIB_SAPP`: 27 exact image,
local-piece and gap-field adapters reduce errors to 41, with 7/26 TUs compiling.
Raw C/ASM and the accepted game/Program are unchanged. `source_views/` holds
replayable machine/markup proofs, the first unadapted compiler baseline,
coverage of every error and the boundary-review queue. Verification recomputes
the edits; only `st_source_tree.py` writes source. A separate declaration-only
compiler control under ignored `.st-local/` exposes 18 previously hidden
writable-string warnings: the control has 50 errors/64 warnings, the final view
41/64. No warning is suppressed. The per-address gate rejects new errors and
any additional diagnostic beyond that control; no ABI or member type changes.

Q-064 adds `docker/run.sh library-breakpoints LIBRARY_OURLIB_SAPP`: an isolated
read-only callback projection replaces only the exact synthetic INT3 p-code
tail with an output-free real breakpoint and machine-proved continuation.
All 22 sites in 19 functions have complete High CFG/token proofs. Non-INT3
call/return anchors and direct targets, Listing/High signatures, protections
and the seven unaffected bodies remain unchanged. The real SIGTRAP fixture
continues after INT3; no abort, no-op or guessed source tail is used.
`breakpoint_view/` and `breakpoint_debt/` below the scope bind evidence/baseline
and compiler results; `src/library-projections/OURLIB/SAPP` is the separate
sole-generator-owned result, not the accepted game or raw library reference.
All 27 storage adapters are re-proved against the new markup. **18/26 TUs now
compile, 19 errors and the same 64 warnings remain**. The per-address compiler,
signature and generic-declaration/tower checks pass; no member ABI is accepted.

Q-065 adds `docker/run.sh library-boundary LIBRARY_OURLIB_SAPP`. It keeps the
26-member selection but expands read-only inspection from 111 to 323 functions
(212 additional callers), covering 119,218 instructions and 470 exact direct
sites into 15 relevant targets. The earlier 28-caller estimate missed SSA
producers and machine forwarding chains. All 19 errors have explicit evidence/
refusal rows. Two transparent wrappers and one all-path full-EAX constant
callee also expose a hidden void-return conflict at `006E3A70`; its helper
returns 0/0xFFFFFFFC and the wrapper's caller tests the unchanged full EAX.
This is machine evidence, not a compiler-directed type proposal. Computed and
dynamic frontiers remain open. No ABI/type mutation occurred; source debt is
still 19 errors/64 warnings. `boundary_audit/` binds the plan, fresh machine
facts, caller/parameter/return reports and fully replayed summary.

Q-066 is in progress. The user approved bounded shared-helper work with
machine-derived types and regression gates; a manual declaration is protection,
not evidence. `library-return-trial` derives full-EAX wrapper returns without
trusting the callee's nominal signature, probes them in a rolled-back Ghidra
transaction, checks whole-Program declarations/types, the existing ABI fixtures,
exact call/return anchors and per-address source/compiler nonincrease. The
independent before compiler control must reproduce the accepted library debt.
`library-return-apply-trial` tests the exact promoted candidate on a fresh
temporary reimport of the packed checkpoint, then saves and reopens that clone.
It does not update the authoritative Program or accept the library ABI. Read
`docs/library-return-trial.md` for the commands and proof restrictions.

The first verified trial proves one return (`006E3A70`) and checks all 10,407
Program declarations. Both 26-TU compiler controls retain 19 errors/64 warnings;
this corrects the hidden EAX/void contradiction only. A real saved/reopened
temporary clone reproduces the candidate semantic fingerprint, but the
authoritative Program/corpus/source/checkpoint are unchanged. The compact
`return_trial_audit/` report is not a new acceptance receipt. There are 281
passing Python tests and 112 compiled Java sources. A real stale-plan test
exposed a shared runner bug (logging disabled shell fail-fast inside function
commands); that is fixed with an explicit negative regression test.

Continue with coupled shared output-buffer/forwarded-return proofs, then
linked-node and consumer-local payload domains. The old lock-helper label was
incorrect: the inspected routines traverse/insert/remove linked nodes; names
must not establish types. Shared helpers extend beyond the 26 selected functions
into accepted game boundaries. Preserve manual/imported work and require a new
accepted Program/export/source/snapshot cycle after any persistent production
change. Read `docs/library-boundary.md`. Q-057–Q-059 stay closed; no mass library
implementation, CRT replacement or linking yet.

The current headless export receipt is `passed` with Program semantic hash
`03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`
and corpus manifest hash
`f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`.
The manifest binds portable `program.json` metadata as
`3bb8a76833b385eab3616325d3bd622ddaea5741bd8c60a99eb35c483ad7d761`.
The manifest binds `pseudocode_runtime.h` as
`7cfc0521a1f5c0c81be5a86a0faa5dc3e3e293790665ae468b92b83606bfc735`.
Obtain the current repository revision and worktree status from Git; do not
embed a soon-stale commit identifier in this handoff.

The accepted corpus contains 10,407 function records, 5,035 bodies, zero failed
bodies, 1,546 excluded library functions, 3,826 thunks, and 3,192 typed
physical-vtable slots. Export and ABI gates pass; the export receipt retains
four non-blocking warnings and zero hard regressions.

The canonical Git/LFS Program checkpoint is the deterministic normalized
`ghidra/ST.exe.gzf`: 29,424,163 bytes with packed SHA-256
`2d6aa66b08646c9fb581b721efcda59ca6588aa01e4ced057559be965272f1d3`.
Its normalization is
`zip-dos-time-1980-01-01+private-metadata-v5`: ZIP time, database revision
times, database owners, and absolute workstation paths are removed before the
LFS hash is calculated. Two strict packs of the live ignored project were
byte-identical, and a fresh temporary-project import restored the exact
semantic hash above. The expanded `proj/` database remains ignored local
working state.

The replacement Git history carries the canonical GPLv3 `LICENSE` and an LFS
packed Program checkpoint from its root commit onward; no expanded `proj/`
database is reachable. A whole-history audit covers Git paths and blobs,
non-Ghidra LFS payloads, and every inflated GZF payload. Concrete workstation
paths, database owner identities, database revision times, and wall-clock data
in log-like artifacts are forbidden. Commit author dates remain intentional
Git metadata and committer identity/date must exactly match the author.

The current quality inventory contains 1,049 anonymous-shape occurrences,
14,577 undefined types, 5,644 casts over generic fields, 1,103 raw pointer
offsets, 459 raw indirect calls, 239 canonical casted call results, 261
return-width artifacts, 462 residual stack-slot-reuse occurrences, and 362
unresolved register inputs. The counts overlap and are occurrences across all
exported `functions/**/decomp.c`, not independent recovery facts. In total,
4,347 of 5,035 bodies have at least one quality row.

`tools/st_source_tree.py` emits all 5,035 bodies as 328 C++17 translation units,
with 1,044 bodies under proven original paths and address-stable
`st::fn_ADDRESS` implementations. It generates 1,147 physical-vtable member
wrappers, 1,396 source-member wrappers, 37 exact indirect member wrappers, and
2,321 exact unnamed field views. The strict generated-source readability
profile contains 2,354 generic undefined declarations, 1,383 pointer-boundary
casts, 459 raw code calls, and 529 `unaff`/`extraout` occurrences.

The current fixed Docker Clang audit uses C++17, MS extensions, an ILP32 target,
and a limit of 64 errors per translation unit. It passes all 328 units with zero
errors and zero warnings. The tracked
deterministic source manifest is
`61783544f94bb833e902b34ef2b5c96d347db93e1dc34903319993af01ab6bdb`.
`config/source-compile-regression-baseline.json` binds this accepted compiler
state and has SHA-256
`e7b51b2c90ac1bbab01adcc5fc3667bab832361f3f94b6f995ab17ff42dcc539`.
The ratchet passes with zero regressions; raw compiler output remains ignored
under `.st-local/`.

Q-056 is complete. The source generator preserves variadic physical vtable
prefixes with template forwarding, applies fixed physical member boundaries,
materializes exact output/promoted stack lifetimes, resolves exact address-valued
functions and globals, gives CPUID/opaque High values explicit boundaries, and
emits exact `STMessageArg` facets. The former 63-call variadic-wrapper cluster,
all undeclared identifiers, and all unaddressed template errors are closed.
Eleven call-arity errors remain at ten stable addresses and belong to ABI
recovery, not to the removed wrapper-family defect.

Q-058 is complete. CFG-aware receiver tracing recovered 35
additional primary-vtable calls in `STGameObjC::FUN_004845e0` across slots
`0x2c`, `0x7c`, and `0xbc` while keeping its generic parameter ABI neutral.
The new persistent callable-receiver pass audited 95 dense parameter-origin
families and installed only the one complete family at `00493D10`: 41 exact
calls through one unanimous non-void slot. Storage reuse, unresolved incoming
callee-saved arguments, mixed ABI, and incomplete extent are hard rejection
conditions. The callback-field audit now records 43 exact machine stores and
ten generated-field candidates, but applies none because no candidate yet has
the complete trusted-target ABI plus same-member indirect-call chain. This is
an expected evidence boundary, not an empty analyzer result.

The following Q-058 slice is also accepted. Linked-library classification now
uses Ghidra Function tags as well as namespaces, so 142 tagged runtime callsites
are no longer mixed into the application-dispatch queue. Exact call-boundary
parameter flow can additionally give one generic transported pointer an
address-local physical-base view when a hash-intact generated partial structure
has at least two concrete fields, its whole layout is an exact prefix of one
unique base, and every indirect slot ABI agrees. This recovered 14 calls in
`00435B90` as `STSprGameObjC` slots `0x2c`/`0xec` without persistently retyping
the reused `int *` parameter. The final corpus contains 459 raw indirect calls,
305 ownerless `__thiscall` functions, and 311 canonical casted call results.
This meets every Q-058 directional threshold while preserving all 3,192
physical slots and every manual/imported ABI. Export, ABI, source-readability,
compiler-regression, and packed-snapshot round-trip gates all pass; the fixed
compiler audit is 312/328 translation units with 35 addressed errors and zero
regressions.

Q-057, Q-058, and Q-059 are complete. The dedicated Q-057 closure contains
2,154 rows: 239 resolved, 547 neutralized, 1,368 honest review rows, and zero
machine-proven conflicts. All 107 automatic lifetime proposals are at
confirming `unchanged`, and the return frontier has no automatic proposal.
Q-059 is revalidated against the same Program/source state with 1,103 fully
classified raw offsets, 1,337 anonymous-shape review occurrences, no safe merge
frontier, and no compile/ABI blocker.

## Ordered next work

Continue the link-clean 32-bit reference milestone in
`docs/post-q059-build-runtime-port-roadmap.md`. The Q-060 linker inventory and
Q-061 library-scope shadow audit are complete. Next implement one receipt-bound
SAPP reference-body export, preserve its LIBRARY ownership, measure its own
compile/ABI debt and add independently validated evidence adapters before
enabling scoped mutations. Existing library-skipping analyzers remain disabled
for this mode. Do not satisfy missing definitions with zero-filled globals or
no-op functions. Preserve the Q-057/Q-059 closure audits as behavior-facing gates.

## Historical pre-compiler checkpoints

The following paragraphs retain the evidence trail from earlier accepted
checkpoints. Their embedded uses of “latest” describe that checkpoint, not the
authoritative run summarized at the top of this file.

The refresh recovers the panel factory vptr stores as
`BldBoatPanelTyVTable`, `BldObjPanelTyVTable`, `IntercomPanelTyVTable`, and
`PlayPanelTyVTable`; the former `PTR_GetMessage_*`/`undefined ***` forms are no
longer present. The `0040CDB0` cleanup chain now uses an `STGameObjC *` and
`FreeAndNull(&object->field_009F)` followed by named generated fields. A generic
interprocedural receiver rule repaired `005F0A30` from the undersized
`STBoatC *` view to `STSprGameObjC *`; an EBP-context ABI rule removed the fake
fastcall ECX/EDX parameters at `00753FD0` and `00754185`, after which
pointer-shape recovery installed their fixed-offset context records.

The former `004AE0B0` warning is fixed in the Ghidra database. The original
binary has four dword switch targets at `004AED14..004AED23`, followed
immediately by byte lookup data at `004AED24`; Ghidra had mistaken bytes
`00 01 03 03` for a fifth target `03030100`. The general
`STJumpTableBoundaryAnalyzer/Applier` proves exact computed-jump references,
consecutive in-function targets, the first non-executable following word, and
an independent indexed byte read before considering an override. Of 407
machine candidates, only two tables in the sole freshly warning function were
automatic. A confirming decompile reports zero truncation warnings; this is a
normal Ghidra finite switch override, not exporter suppression or binary repair.

The latest cross-cutting pass promotes one source family only from the
combination of a unique recovered source basename, several semantic function
names, and exact interprocedural first-parameter flow. Seven exact flows across
six destinations, including `DibPut` and `CPanelTy::PaintBRLife`, promote the
single hash-owned shape `AnonShape_006B5B10_E0D06CF1` to
`RecoveredSourceFamily_dibcopy`. Type lifecycle performs the exact one-source
identity replacement; basename or geometry equality alone still does nothing.
This accounts for the broad anonymous-shape reduction from 4,829 to 4,151.

The generated packed global record now has 223 observed fields, 106 concrete
types, and 11 exact `DArrayTy *` members. A pointer field requires both a store
from a locally typed pointer and an independent same-type consumer; the
decompiler's intermediate `(int)` cast cannot win over that pair. The analyzer
and applier reached `updated=0, unchanged=1`. The proven recursive node also has
exact `short` fields at `+0x04/+0x06` and `int` fields at `+0x40/+0x44`.

Exporter presentation now splits closed integer-only lifetimes from pointer SSA
names, removes dead but not live `code *` declarations, folds exact trailing
bulk-zero bytes, removes a redundant `(int)` only when an exact narrow integer
member is immediately converted to `double`, and fingerprints only structure
members actually rendered by the cached function. The pathing-grid product is
an `int`, recursive-node field casts render as member accesses, and the former
`CONCAT31` record-byte return is an ordinary `byte` return. The final detector
also distinguishes a genuine `.packed` member from the substring in
`g_packedRecords_*`.

Strict narrow-return recovery remains unchanged. Automatic application still
requires the same exact `AL`/`AX` definition on every callee return path and
complete caller CFG coverage with only matching narrow reads or explicit `EAX`
kills. The confirming pass found zero additional safe candidates; the remaining
1,062 artifacts must not be mass-retagged.

The exporter also normalizes exact same-base low-byte/word replacement,
runtime-stride typed DArray addresses, and interior addresses in generated
fixed-stride global record arrays. The corpus contains 697 low-piece helper
calls, 434 `DArrayAt<T>` views, and 71 `STRecordByteAddress` views. Relative to
the retained baseline, `dynamic_array_indexing` improved 318 to 76,
`flattened_global_record_array` 92 to 36, and
`packed_or_unaligned_piece` 1,402 to 1,047. These helpers assert address/bit
identity only; they do not invent a semantic field name.

`STLocalLifetimeAnalyzer` now compares recursively unwrapped equivalent
typedef/pointer types before recording conflicts. This removes the large false
`LPSTR`/`CHAR *`/`char *` cluster: proposals are 458 with 36 automatic rows and
175 conflicts, down from 605 proposals and 328 conflicts. Remaining
`int`/`uint` and `bool`/`byte` disagreements remain review-only. Geometry alone
still cannot establish cross-owner identity, and the remaining 16,278 undefined
types are an evidence-led recovery surface rather than a bulk-retagging target.

The then-authoritative `full-export` was run
`8538b1d383ad26576d5461f823403092b4baa8e1b85900d2273457d261b6e4e6`.
Its tracked accepted projection is the source of truth; ignored run archives
are disposable diagnostics and need not be retained. The run completed in
`01:02:32`, with semantic hash
`f0f858cf3aabc4032bbadce4171569b8d07d5f142fa4be7f2da906d020795e46`
and manifest hash
`c50f69731d4b65aa723f0d10b4d195aa11b1dfea6a99c2daf8b866f628c55a90`.

Ghidra's load preflight accepted all 87 Java scripts with zero build failures.
The export receipt is `passed`; the gate reports zero hard regressions, 10,392
internal functions, 5,712 exported bodies, and zero decompilation failures.
All ABI phases passed, including `accepted-refresh`; the generated raw
fixture baseline is verified, all 2,409 accepted typed vtable slots are intact,
and the broad gate reports zero hard regressions and three stage-transition
warnings. The
Program semantic hash equals the accepted receipt.

The latest layer fixes a generic pointer-arithmetic error in
`STPointerShapeAnalyzer`: decompiler `T * + n` offsets are now scaled by the
current rendered pointee width unless an integer cast proves byte arithmetic.
Corrected broad geometry remains review-only, while a closed local returned by
one call, consumed by an internal generic-pointer parameter, and used at fixed
offsets may receive a consumer-local record view. The first pass enabled four
targets and performed seven type/local operations; the confirming pass reports
`target_apply=0`, `anonymous_types=0`, and `failures=0`. The loader consumers at
`005F10D0`, `0062CCA0`, and `00630430` now read an `int field_000C` rather than
`*(int *)(local_8 + 6)`. The heterogeneous `mfAObjLoad` producer was not
specialized: its proposed neutral `byte *` ABI remains preserved behind the
existing USER_DEFINED baseline.

Exporter normalization now recognizes exact structural pointer advances in
fixed `REP MOVS` loops and exact three-term row-major grid expressions. The
accepted corpus folds the 133-byte and 608-byte record copies at `00648620` and
`006684E0`, and contains 437 `STGridAt3D` calls across 160 functions. The logic
version change intentionally recomputed all 5,712 quality/idiom analyses once,
but reused 10,387 of 10,392 Ghidra function decompilations. Relative to the
previous corpus, anonymous-shape occurrences fell by six, casted generic fields
by eight, generic field names by 32, and undefined types by 14. The export gate
passed with zero hard regressions and three improving stage-transition warnings.

The run accepted recursive linked-pointee recovery. The machine prefilter
decompiled 269 of 1,878 owner functions, found four rooted candidates and kept
three review-only. One automatic row combines two independently recovered
partial views at one exact owner field into a 76-byte recursive node with seven
nonzero fields and `Node *next` at offset zero. It reports `unchanged=1` on the
confirming pass, with zero conflicts and failures. The class-layout analyzer
now preserves a hash-owned recursive node over generic `void *` evidence; all
three later class-layout applications report `updated=0`, `unchanged=112`, and
zero generated type revisions. This prevents the former deterministic
`RecursiveNode * -> void * -> RecursiveNode *` fixed-point oscillation.

The run also accepts the generic generated-layout refinement and recursive-node
SSA-lifetime layer. The first pointer-shape pass applied four new generated
targets and updated 24 existing ones; the confirming pass reported no changes.
Its conservative exact-reinterpret rule requires a connected cluster of at
least two adjacent equal-width fields and one weak generated-field seed. Its
constant-index continuation rule requires at least three distinct absolute
members, one explicit address-of use, one positive constant index, and no
variable indexing. These rules contain no program address or ST semantic-name
allow-list.

The first local-lifetime pass applied five recursive-node groups in one
function. Address-restricted passes then converged `2 -> 1 -> 1 -> 0`, followed
by a complete confirming pass with zero changes. `STDecompExport` reused 10,296
of 10,392 function shards and 5,636 of 5,712 quality analyses. Against the
previous accepted corpus, anonymous-shape occurrences fell by 57, casted generic
fields by 129, packed/piece forms by 99, raw indirect calls by one, raw pointer
offsets by three, and undefined types by 78. The 203 additional generic field
names are the expected layout-to-semantic-naming stage transition, not lost
structure.

The three motivating witnesses are now materially typed in the accepted
corpus: `0040AE40` uses one nested record for its former
`pAVar6[1].field_0x3b` tail, `005751F0` reads `field_0000` and `field_0002`
instead of casting the parameter base, and `006DDD50` has no compounded
`undefined4 ******` pointer declarations. It uses the recovered recursive node
and `->next`. One true link cursor still needs a `Node **` view, and Ghidra emits
several generated `temp_<hash>` local names after splitting; both are residual
presentation/lifetime debt and must not be hidden by a whole-local type cast.

## Accepted checkpoint history

Commit `39097bd736` is the historical safety rollback checkpoint, not the
current repository HEAD. Current HEAD is `1f3485e8e423`; the working tree after
it contains the accepted element-scaled pointer, consumer-local loader-view,
structural-copy, and row-major grid normalization layer. Its accepted
Program/corpus is the `8538b1d3...` run above. The rejected dispatch
experiment is not present in
that Program, scripts, generated recovery output, or corpus. Its ignored run
archives, analyzer cache, semantic marker, and untracked Ghidra database
generations were quarantined outside the repository so a future launcher
cannot mistake them for current evidence.

The ABI fixture gate described below was the first post-rollback safety task
and remains mandatory. Do not put prototype, return, virtual-method, or
dispatch-interface mutations ahead of that gate.

That first queue item is now implemented in source as `STAbiRegressionGate`.
It compares every accepted typed vtable slot with the current Program (merging
physical aliases by table address),
rejects a new class-vptr to synthetic-dispatch transition, and freshly
decompiles the data-driven sentinels in `config/abi-regression-rules.tsv`.
Intentional changes require an exact baseline/candidate fingerprint pair in
`config/abi-regression-transitions.tsv`; unused transitions are warnings and
must be removed after acceptance. `STRecoveryPipeline` invokes the gate at ABI
startup and at ABI barriers before broad consumers, snapshots the exact policy
bundle into each ignored run archive, and preserves the small sentinel bodies
inside a failed export's accepted baseline. The successful run named above is
their runtime confirmation.

Runtime attempts `73c493b12b54...` and `bca1c3fbab79...` both loaded all 81
scripts with zero build failures and left the Program unchanged, but the
startup gate stopped on the same three artifact counters for `005F0A30`:
`extraout_ 0 -> 2`, `in_stack_ 0 -> 6`, and `unaff_ 0 -> 6`. The second run
confirmed `c_code=true;syntax_tree=true`, disproving the initial profile-only
hypothesis. Accepted and candidate function boundaries were identical, all
2,409 typed vtable slots and 59 class vptrs passed, and the freshly observed
Program semantic hash still matched the accepted corpus.

The actual bug was comparison across representation stages: the current body
was a fresh raw decompile while the accepted `decomp.c` had passed through
exporter normalization. Token metrics now use generated
`abi_fixture_baseline.tsv` raw counts/body hashes, bound to the accepted
manifest, Program semantic hash, rules hash, and decompiler profile. Bootstrap
or replacement is allowed only when a fresh Program fingerprint equals the
`passed` receipt; an `accepted-refresh` phase runs only after the broad export
gate passes. Do not add a reviewed transition for these false deltas. The raw
baseline has now been confirmed by a complete `full-export`.

A synthetic dispatch interface must never replace a class's physical vtable
pointer in Ghidra. The rejected experiment did so for `TLOBaseTy`; neutral
dispatch signatures then lost real stack arguments and introduced false narrow
returns, `extraout_*`, and `in_stack_*` artifacts. Treat such interfaces as
audit metadata until a representation is proven not to affect physical slot
types or decompiler ABI.

One non-semantic idempotence issue remained: `STUtilityFunctionApplier` reported
`changed=0` but raised Ghidra's volatile modification counter by repeatedly
setting identical owned comments/tags. It now compares the complete replacement
comment and checks tag membership before writing. This source-only fix compiles
with the pipeline and analyzer changes against Ghidra 12.1.2/JDK 21; it does not
require another corpus export.

## Historical accepted semantic layer

`STRecursivePointeeAnalyzer/Applier`, the generated-layout refinements in
`STPointerShapeAnalyzer`, and the recursive-node support in
`STLocalLifetimeAnalyzer/Applier` are the latest accepted P3 layer. They are
generic and contain no image-address or semantic-name
allow-list. Candidate identity is the exact generated owner datatype path plus
field offset. Automatic application requires two root loads, two self-link
traversals, two independently recovered partial generated views, at least three
nonzero fields, non-overlapping geometry, and unchanged owner/source hashes.
The applier creates a deterministic recursive node, installs `Node *next` at
offset zero, changes only the proven root field, and refreshes both layout
hashes. It preserves manual/imported, concrete, stale, COM/table-like and
geometry-only matches.

The full accepted run scanned 269 machine-prefiltered functions and produced
four rooted audit rows, only one automatic. The accepted
witness combines two partial views under
`ST3DSMAPContext+0x140` into a 76-byte node with seven nonzero fields. The first
apply reported `applied=1`; the complete fixed-point run then reported
`apply=1`/`unchanged=1`, all ABI gates passed, the broad export gate passed with
no hard regression and three stage-transition warnings, and the headless
project save succeeded. `STClassLayoutAnalyzer`
and its applier contain a generic hash-owned-recursive precedence rule plus an
applier-side stale-TSV guard, so generic pointer evidence cannot downgrade the
node on a later pass.

`STPointerShapeAnalyzer` additionally accepts two closed forms which Ghidra
otherwise leaves as raw casts. A constant-index generated tail is interpreted
as a continuation of the same record only with one fixed positive index, at
least three distinct absolute members, an address-of witness, and no variable
subscript. Exact scalar reinterpretation refines generated fields only as a
connected adjacent same-width cluster rooted in a demonstrably weak generated
member; a lone widened compiler load is audit-only. Exact-covered weak subfields
are suppressed, while overlaps and manual/named layouts remain protected.

`STLocalLifetimeAnalyzer/Applier` can carry a hash-intact recursive member type
through exact field load/store/address and same-size cast anchors. Same-typed
groups are isolated only when heterogeneous siblings would otherwise compound
the recovered node into an undefined pointer tower. The applier re-decompiles
and reattaches each proposal to the same machine anchor before reporting it as
applied. The pipeline follows only changed function addresses to convergence,
then regenerates one complete canonical report.

The dispatch/callback source changes from the preceding checkpoint compiled and
ran successfully in the latest accepted run:

- `STIndirectCallAnalyzer` emits the polymorphic interface and its tail ABI as
  `apply=0` audit rows;
- `STIndirectCallApplier` refuses old dispatch-interface, dispatch-tail, and
  obsolete hard-coded `create_base_vtable` rows even if a stale TSV enables
  them; the dead creators were removed from the applier;
- the historical accepted `STGameObjCDispatchVTable` remains installed until a
  separately gated migration can preserve useful tail evidence without a class
  vptr substitution;
- `STFunctionPointerFieldAnalyzer` retained exact observed/rejected target
  stores, reported STORE/prefilter counters, and stopped accepting bare
  `USER_DEFINED` source as ABI evidence. Runtime evidence was conclusive: 1,138
  machine candidates all came from indirect calls, there were no machine store
  candidates, no exact structure-field stores, and no trusted stores. The 258
  proposal rows were therefore call-only observations rather than callback
  candidates.

That negative result is now cheap and runtime-confirmed.
`STFunctionPointerParameterAnalyzer/Applier` handles callbacks passed as
ordinary stack parameters. It follows the complete machine chain
“exact function address (or null) at every observed direct callsite -> one
callee stack parameter -> indirect call through that parameter”. Automatic
application additionally requires at least two exact target sites, one observed
callback argument count, matching caller cleanup for cdecl calls, and a
unanimous target ABI derived from ECX use and `RET n`. Unknown arguments,
manual/imported signatures, concrete parameter types, or any ABI disagreement
remain review-only. Generated type identities use addresses derived from the
binary; the heuristic contains no ST image address or hand-authored type/name
allow-list.

Direct-call arguments are reconstructed with a bounded backward CFG proof, not
a same-basic-block `PUSH` counter. This is necessary for VC6 code which
pre-pushes an outer callback argument, calls a helper, performs partial/combined
stack cleanup, and only then pushes the remaining outer arguments. The cdecl
cleanup proof likewise follows later direct calls and their machine `RET n`
until the observed callback stack depth is exactly balanced.

The accepted corpus contains a concrete runtime-independent witness for review:
`004F3540 CPanelTy::PaintBut` calls through its generic fifth stack parameter
with three pushed words, while 15 direct calls through thunk `004022D9` pass
exact callback thunks such as `00402BE4 -> 0052A3E0`. The caller pre-pushes that
callback before a cdecl text helper and removes only the helper's two words
before pushing the other four outer arguments. The callback targets use cdecl
`RET 0`; their existing one-parameter Ghidra signatures therefore must not be
blindly copied into the three-word callback definition. This witness motivated
the generic CFG/stack proof but is not present as a Java address exception.

The pair runs after the broad structural fixed point and before callback
fields/general indirect calls, then participates in final export indirect-ABI
stabilization. It is cached by semantic Program/source/output hashes. Run
`85fe7d...` compiled and executed it: 5,712 functions and 42,453 direct calls
were scanned, 25 callback parameters were reported, all 67 backward-CFG
callsite reconstructions completed, and the broad export gate passed.

Run `7f9676d...` confirms the symmetric generic-type fix. Five rows have
complete coverage, sufficient exact target sites, one machine ABI, a
replaceable generic parameter, and no manual/imported baseline. They were
applied once and the confirming run reports `unchanged=5`, `conflicts=0`; the
other 20 rows remain review-only. The accepted corpus improves
`raw_indirect_call` by seven and `undefined_type` by five with every ABI gate
green.

The pipeline drains headless auto-analysis with synchronous
`startAnalysis(..., false)`: Ghidra 12.1.2's headless `waitForAnalysis()` tries
to save analyzer timing data outside a Program transaction after the actual
queue has completed. GUI mode retains `waitForAnalysis()`. If an applier reports
no mutating row but an idempotent/rolled-back row transaction advances only the
volatile modification number, current analyzer stamps are rebased without
relaxing source/dependency/artifact hashes. The warm run exercised this path
and avoided duplicate heavy decompilation.

The following sections are a chronological implementation/failure log. Any
future-tense rerun checklist in that history has been superseded by the latest
accepted run above unless a later section explicitly reopens it.

## Historical rejected run and then-pending source changes

The latest attempted `full-export` is archived as
`4c895a48ac0d63b17166c492578bad6adf808bb0f7cf8efe50e3303e05e9f549`.
It ran for 3,164.747 seconds (`00:52:44` rounded for console display), changed
the Program modification counter from `3` to `415`, exported all 5,712 bodies
without a decompilation failure, and was correctly rejected by one hard quality
regression: `return_width_artifact 1078 -> 1079`, isolated to function
`006DC050`. Other guarded quality counters improved overall, including
`undefined_type -65` and `raw_pointer_offset -47`.

The regression is an x87 stack-survivor presentation artifact, not a widened
return ABI. The exact machine sequence saves a lower x87 value with non-popping
`FST`, calls `__ftol` on the top value, then multiplies a newly loaded integer by
`ST1` and stores it to another member. A generic exporter proof now substitutes
the exact saved member for the single `extraout_ST0` occurrence only when this
entire sequence and both receiver offsets agree.

The same source set adds:

- stable function-body analysis-cache identity, so unrelated exporter I/O or
  manifest edits no longer invalidate every body audit;
- a previous-verification rejection identity in `STLocalLifetimeApplier`, which
  prevents apply/rollback churn from advancing Ghidra's modification counter on
  every unchanged run;
- `STFunctionPointerFieldAnalyzer/Applier` for exact stored-address → generated
  field → indirect-call chains with one trusted target ABI;
- `STInlineAggregateAnalyzer`, consumed by the class-layout pair, for complete
  typed `REP MOVS` nested members and exact `REP STOS` span evidence;
- fixed-array extent inference from a zero span only when independent indexed
  stride evidence agrees;
- C++ `nullptr` presentation for typed `(T *)0x0` spellings;
- wall-clock timestamp removal from committed manifests and run metadata, while
  the pipeline prints total elapsed time as `HH:MM:SS` in a `finally` block.

These pending scripts compile against Ghidra 12.1.2/JDK 21, but their runtime
proposal yield and the repaired export gate still require the next local
`full-export` run.

## Source fixes made after the failed run

### Whole-corpus transactional export

`STDecompExport` now:

1. creates an ignored sibling `.ST.exe.export-<uuid>` directory;
2. seeds it from the preceding corpus using hard links, with copy fallback;
3. reuses fingerprints and writes replacements only in staging;
4. writes all function artifacts and root indexes;
5. promotes the complete directory with a rename, restoring the prior corpus
   if promotion fails.

An exception or cancellation therefore cannot mix old and new Program states.
The per-file writer already uses atomic replacement, so hard-linked source files
are never modified in place. Stale staging/rollback directories are ignored by
Git.

`STRecoveryPipeline` now writes an atomic `incomplete` export receipt before
calling the exporter. The regression gate replaces it with `passed` or
`failed`. Both `incomplete` and `failed` cause the next run to recover the
accepted `pre_export/` snapshot instead of blessing an interrupted/rejected
corpus. A compatibility check also recognizes the latest archived failed run
with a `pre_export/manifest.json`, so this particular old stale-`passed`
incident recovers the correct baseline automatically.

### Analyzer/applier mismatches found in the same run

- `STUtilityFunctionAnalyzer` missed `006AAC10` `MemAllocClear` because it
  required two exact rendered `REP STOSD`/`REP STOSB` spellings. Exact
  `memallcl.c` provenance plus one genuine repeated string-store zero-fill now
  proves it; optimizer tail spelling no longer causes a false negative.
- `STGlobalDataAnalyzer` proved the unique named constructor store
  `InterSystemC::InterSystemC -> 00802A28` but rejected the singleton because
  other code takes `&global`. Ordinary `T **` address-taking is now compatible
  with a dominant unambiguous constructor store of `T *`.
- `STPointerShapeAnalyzer` already allowed weak `short *`, `ushort *`, and
  `word *` baselines, but `STPointerShapeApplier` still called them concrete.
  Their replaceability rules are now synchronized. The immediate affected
  parameters are `00574920`, `00575120`, and `005751F0`; normal layout,
  ownership, conflict, and typed-call thresholds still apply.
- Pointer-shape and DArray-element analysis now retain the ordinary 30-second
  decompiler budget but use 120 seconds for bodies of at least `0x4000` bytes.
  This covers the sole current timeout, the 49-KB
  `0044EE30 STBoatC::GetMessage`, without slowing normal functions.
- `STAbiConsistencyAnalyzer` can now recognize a qword parameter copied in two
  dwords into an eight-byte owner field which is independently consumed by an
  x87 double read. This is intended to finish parameters 11 and 12 of
  `006DC050` without depending on a manual field already being named `double`.
- `STAbiConsistencyApplier` now resolves Ghidra's unsized `/undefined` return
  baseline as one-byte `undefined1` when reconstructing an otherwise unrelated
  full prototype. This fixes the observed `0074C613` conflict without
  pretending that a semantic return type has been recovered.

The remaining DArray/local-lifetime conflicts in the reports are expected
verification failures for inseparable or changed SSA merge groups. They must
not be forced into one persistent Listing type.

## Required next run

Run `STRecoveryLauncher` in Ghidra and select `full-export`. Use only the
authoritative paths already inferred by the launcher:

No individual paths are required:

- analyzer root: `<repo>/recovery`
- proposal TSVs: `<repo>/recovery/ST.exe/*.tsv`
- export root: `<repo>/decomp`

Expected checks after completion:

- build preflight: all 83 Java scripts load with zero failures;
- `function_pointer_parameter_summary.txt`: candidate, exact-target, unknown,
  proof-stage, baseline-eligibility, proposal, and auto-apply counts are
  plausible. With the unchanged accepted Program, five rows should become
  automatic; inspect per-row caller-cleanup evidence in the proposal TSV;
- `function_pointer_parameter_proposals.tsv`: every `apply=1` row has complete
  direct-callsite coverage, at least two exact target sites, one argument count,
  and one machine ABI;
- `function_pointer_parameter_apply_report.tsv`: no conflicts; the first pass
  installs the five proven definitions and a confirming pass reports them as
  `unchanged` with the remaining rows review-only;
- `indirect_call_proposals.tsv`: dispatch interface/tail rows are `apply=0`
  audit rows;
- `indirect_call_apply_report.tsv`: no dispatch view or synthetic tail is
  applied; an intentionally replayed old proposal would be `preserved`;
- `function_pointer_field_summary.txt`: machine store candidates, p-code STORE
  operations, exact field stores, and trusted field stores are reported;
- `function_pointer_field_proposals.tsv`: observed and rejected stores retain
  their exact evidence and reason;
- Program semantic state is expected to change only through those independently
  proven callback parameters;
- `export_receipt.json`: final status is `passed`;
- all ABI barrier summaries and `export_regression_report.tsv`: no errors or
  hard regressions.

Do not update a hash or delete `decomp/` if the gate rejects the result. Inspect
the report and preserve the retained accepted baseline.

## Current generated and project-file caveats

Generated `recovery/` reports and `decomp/` files belong to the successful
accepted run. Preserve unrelated changes; the next successful export replaces
the corpus transactionally.

Do not delete, restore, rename, or otherwise manipulate live Ghidra journal
files. Never start a second headless writer while the project is open.

## Validation performed

The dispatch guard and optimized callback-field pass compiled and completed
against Ghidra 12.1.2/JDK 21 during run `c67bb0...`. The function-pointer-
parameter pair and scheduler integration compiled and completed during accepted
run `85fe7d...`; only the corrected generic-undefined predicate and the added
summary counters remain pending runtime validation.

## Historical address-free continuation after that validation

The following source changes were made later through the former network-mounted workflow
from a machine without Ghidra. They have passed `git diff --check`, a balanced-token scan over all 77 Java
scripts, helper-definition/duplicate-control-flow checks, and source literal
audits, but **have not been compiled or run in Ghidra yet**:

- removed `STCuratedRecoveryApplier`, `STProjectStateAudit`, and the tracked
  `curated_recovery*.tsv` inputs/reports;
- added a bootstrap migration which retires `RECOVERED_CURATED_PROPOSAL`, keeping
  a semantic leaf only when an independent debug/source/message/constructor/
  destructor tag exists;
- removed vtable owner seeds, DArray helper address sets, fixed CRT bounds, fixed
  player-record geometry, and exporter presentation exceptions tied to ST image
  addresses;
- `STUtilityFunctionAnalyzer` now discovers its helper identities from source
  provenance plus machine/decompiler behavior; recovered addresses are proposal
  output only;
- `STUtilityFunctionApplier` installs an ID-specific `RECOVERED_UTILITY_*` tag in
  addition to the generic tag. Global-record, ABI, DArray, and class-array passes
  consume that semantic identity instead of a helper address or leaf name;
- `STLibraryAnalyzer` infers the dense VC6 CRT cluster from named runtime anchors
  and a caller-qualified short tail;
- `STGlobalRecordAnalyzer` derives base/stride/count from the guarded
  `GetPlayerRaceId` machine flow plus independent total/boundary evidence. It no
  longer seeds any player field or requires `DArrayTy`/`STPlayerTempSlot` merely
  to apply the observed record geometry;
- the old `STPlayerTempSlot` bootstrap and pointer-shape address-arithmetic branch
  were removed. The installed structure is marked `[ST_VIEW_ONLY]`; only
  script-owned locals that still point to it are reset, and lifecycle then
  recognizes its direct Pointer/Array derivative chains without traversing
  through owner structures;
- the hand-written 27-byte `STControlCommand` bootstrap was also removed. An
  installed script-owned copy is marked `[ST_VIEW_ONLY]`; access and discriminator
  passes, rather than a baked field list, now own any recovered command shape;
- bootstrap signature demotion now requires an old debug/script provenance tag
  in addition to family evidence, so a coincidentally named manual signature is
  not rewritten;
- `STDArrayElementAnalyzer` reuses a generated specialization's stable identity
  but no longer copies its fields back as fresh evidence or lets an old layout
  bypass the normal access threshold;
- the pipeline no longer persists DArray element types on decompiler locals. The
  first DArray pass removes only exact script-marked legacy locals (plus obsolete
  script-owned generated-pointer hashes), while protecting USER_DEFINED and
  IMPORTED variables; later passes update descriptor/element structures only;
- fixed-point accounting cross-checks mutating report rows against the Ghidra
  Program modification counter, fingerprints proposal/apply state to detect a
  cycle immediately, permits up to 12 deep and 24 bootstrap/structural passes,
  and reruns the expensive prototype analyzer only after a real repair;
- the whole-program PointerShape, SwitchEnum, DArrayElement, PointerRole,
  DiscriminatedPayload, ControlFlowLabel, and LocalLifetime decompilation phases
  use deterministic parallel batches; SwitchEnum retries only initial timeouts;
- x87 double parameter recovery now applies CUSTOM_STORAGE at the observed x86
  stack offsets. A tag/provenance plus EBP-offset migration repairs older
  script-owned DYNAMIC_STORAGE signatures (including duplicated auto-this)
  without an address allow-list;
- `STGlobalAggregateAnalyzer` now revalidates the former player relation table
  generically from transposed byte SIB indexing, binary comparisons, and an exact
  `N*N` boundary. The structural name is `g_u8SquareMatrixN` (plus a deterministic ordinal only
  on collision); the old player-specific name is no longer seeded;
- narrow prototype recovery may override only legacy debug-tagged USER_DEFINED
  generic pointer returns when exact high-confidence evidence and an unchanged
  baseline agree; imported and concrete semantic types remain protected;
- stale-manual auditing no longer reports ordinary competing inferred class-field
  candidates as proof that a preserved concrete field is stale.

The Java source audit now finds zero embedded executable/data address literals in
`scripts/*.java`. Addresses remain in generated reports, exported identities, and
historical documentation examples, where they are observations rather than rule
inputs.

On the next `full-export`, inspect these migrations specifically:

- the curated tag count reaches zero without losing independently recovered names;
- `STPlayerRuntimeRecord` is rebuilt from observed fields only; old manual names
  such as `tempSlots`, `pgPairs`, `groups`, and `objects` are not carried forward
  merely from state;
- more generally, no installed `STPlayerRuntimeRecord` field is copied into the
  next proposal as evidence; the old structure is only a mutation baseline;
- the three existing script-owned `STPlayerTempSlot *` locals reset, then its
  array/pointer/base type family becomes removable only after use counts reach zero;
- no `ensure_control_command` proposal is produced; an existing script-owned
  `STControlCommand` becomes view-only and is preserved only while live uses remain;
- the old relation matrix is emitted as one high-confidence
  `binary_relation_matrix` row from transpose/binary/extent evidence;
- DArray specializations lacking current real field accesses become review-only
  instead of self-validating;
- the formerly adjacent non-CRT COM function is no longer tagged as MSVCRT.

## Structural fixed-point oscillation found on the next run

Run `2254999966ba...` compiled all 77 scripts successfully, then failed after
24 structural passes (67m13.639s total). Only `STDArrayElementApplier` kept
mutating. Two installed layouts alternated deterministically:

- `FSGSTy_field_1EBEElement` added/removed field `+0x10`;
- `SettMapMTy_field_1F84Element+0x6` alternated `element`/`field_0006`.

This was self-erasing presentation evidence: after a member was installed, the
next decompile hid the raw expression which had proved it. The applier now keeps
the monotonic union of fields selected on any previous pass, upgrades generic
names/types but never lets a weaker rendering erase a stronger script-owned
component, and still refuses manual/hash-diverged layouts. The analyzer does
not count installed fields as fresh evidence and cannot use them to make a weak
container eligible. Structural recovery also fingerprints all proposal/apply
TSVs and aborts a repeated state immediately. DArray pass snapshots now include
field/local/failure TSVs as well as the main proposal and apply report.

Expected next behavior: at most one upgrade pass plus one confirming pass for
these two layouts, instead of 24 passes.

## Full-export regression after the DArray convergence fix

Run `00638208cc97...` compiled all 77 scripts, completed structural recovery,
and reached export in 40m01.347s. The gate rejected four rows:

- 16 apparent typed-vtable-slot erasures;
- two `SetOrderData -> sub_00498D20` name downgrades;
- `raw_indirect_call` `2103 -> 2193` (`+90`);
- `unresolved_register_input` `766 -> 788` (`+22`).

The first and second rows mixed real and gate-level problems. The rejected
corpus under `decomp/ST.exe` showed that a prior vtable rename had removed the
still-referenced `STGroupBoatCVTable`, leaving `/STGroupBoatC+0` as `/-BAD-/`.
That caused almost the whole `+90` raw-call delta. The two physical tables at
`00790508` and `00790728` retained all typed slots under address-suffixed names,
so path/field-name comparison falsely reported type erasure. `SetOrderData` was
an intentionally retired legacy curated name, but `STTypeBootstrapApplier`
changed the name and then threw `Auto-parameter may not be modified`, leaving a
half-retired tag/provenance state.

The source now:

- treats a unanimous named-slot owner conflicting with a constructor owner as a
  semantic conflict while retaining physical `layout_apply=1`;
- migrates an owner vptr before considering old generated-type removal, refuses
  removal while datatype parents exist, and repairs only provenance-marked
  deleted `/-BAD-/` vptr components;
- keys gate vtable identity by generated physical table address plus offset and
  accepts only explicitly tagged heuristic identity retirement (including its
  terminal thunk);
- skips auto parameters during curated/signature provenance demotion and renames
  only after the signature update succeeds;
- recognizes the exact script-installed x87 prototype even if its Ghidra source
  was later promoted, enabling the duplicate-auto-this migration for `006DC050`
  and `006DBD20`;
- assigns exact two-byte custom storage to a `short` while still advancing the
  next x86 stack slot by four bytes, addressing the remaining `0074FC49` and
  `00750080` storage conflicts.

Offline validation against the rejected corpus shows zero physical vtable slot
erasures after address+offset normalization, and the installed x87 prototype
markers exactly match both affected current signatures. All 77 Java files pass
a lexical balance scan and `git diff --check`; these latest changes have not
been compiled or run because this machine has no Ghidra/JDK runtime.

Expected next `full-export` results:

- table `00790508` is physical/review-only under the constructor/slot-owner
  conflict, while `00790728` again becomes the unique semantic
  `STGroupBoatCVTable`;
- `/STGroupBoatC+0` is repaired from `/-BAD-/` to that table pointer;
- curated retirement completes without `Auto-parameter may not be modified`;
- ABI apply reports migration of the duplicate-this x87 functions and no
  two-byte storage-size conflicts;
- all four hard regression rows return to zero. The warning-only quality rows
  still require ordinary review after the gate passes.

## Historical automation boundary

This section records the boundary before the current call-boundary/lifetime
work; use **Latest accepted run** above for current counts. Deterministic
source/declaration assembly is implemented. All 5,720 bodies now
belong to standalone generated translation units, and ownerless `__thiscall`
uses an explicit address-stable free-function ABI rather than an invented
class. The next boundary is compiler-diagnostic reduction: materialize exact
anonymous `field_0x...` views, keep pointer/scalar word roles distinct, lower
only proven virtual member sugar, and repair weak prototypes at their Ghidra
source.

Database-level recovery should then prioritize 1,888 raw indirect calls in 775
bodies, 292 return-width artifacts in 103 bodies, and 474 unresolved
incoming-register uses in 133 bodies. The 18,286 undefined spellings need to be
split by role before ranking; a parameter/return boundary is more valuable than
an isolated local. Generic field names remain a later semantic layer and must
not drive geometry-only merging. A true `Node **` cursor which shares one
inseparable HighFunction group with `Node *` remains presentation debt until a
distinct address-stable lifetime or an exact API boundary proves it.

## Historical suggested commit title

`feat(recovery): refine generated layouts and recursive local lifetimes`

## Callee-cleaned stack-arity recovery

A standalone headless fixed-point pass added a general
`machine_stack_arity_expansion` rule to `STAbiConsistencyAnalyzer`. It does not
special-case a class, function, or address. Automatic expansion requires a
non-manual 32-bit `__thiscall`/`__stdcall` function, one unanimous positive
`RET n`, a current signature shorter than that purge, complete reads of every
incoming byte before any overlapping listing write, and at least one newly
exposed exact x87 double slot. Caller decompilation is deliberately excluded as
circular evidence. A dword loaded once and dereferenced at two or more distinct
`FLOAT PTR` offsets becomes `float *`; other new dwords remain generic.

Two proposals applied and the confirming pass emitted zero proposals:

- `006E25D0`: 4 declared bytes versus `RET 0x24`; recovered `int *`, `float *`,
  three `double` arguments, and a final dword flag;
- `0074FE47`: 4 declared bytes versus `RET 0x0c`; recovered one trailing
  `double`.

The fresh export reused 10,369 of 10,392 function entries and 5,690 of 5,712
body analyses. In `006DDD50`, six formerly identical-looking calls now expose
their distinct floating arguments, proving that the old rendering was an ABI
projection failure rather than recursion or compiler inlining. The standalone
export regression gate passed with zero hard errors; receipt manifest is
`2a5edcbb62e38bdf8254bebac41b9247613daa3a658e2e7bbd10903597b48594`.

## Lifecycle regression and final-pass speed fix

Full-export run `78663d1d21cd...` completed all analysis/export work in
60m16.535s, then the regression gate correctly rejected one hard row:
`raw_indirect_call 2102 -> 2379 (+277)`. Function `0066ACC0` contributed
`+269`, `00668F50` contributed `+7`, `00672440` contributed `+3`, and
`00660180` improved by `-2`.

The cause was the first type-lifecycle apply pass. Its usage index keyed
signature datatypes by Java object identity and failed to recognize a managed
receiver nested under a distinct Pointer instance. It consequently removed 22
live `HiddenThis/AnonReceiver_*` structures, including
`AnonReceiver_0064A970`, even though their class namespaces and exported
function signatures still used them. The same pass also replaced six unrelated
one-byte linked-library discriminator cases with an STGroupBoat case solely
because `DataType.isEquivalent()` reported equal storage.

The source now:

- indexes live uses by managed datatype path while recursively unwrapping
  Pointer, Array, TypeDef and FunctionDefinition containers;
- treats functions owned by a HiddenThis namespace as live uses and repeats
  that check immediately before deletion;
- permits layout-equivalent replacement only with an equal discriminator
  function-address/case key, an exact same-category conflict identity, or an
  equal same-category generated-layout provenance hash;
- detects detached receiver types left behind by Ghidra datatype removal,
  recreates them through `STHiddenThisApplier`, and rebuilds the dynamic
  auto-this signature against the newly managed datatype;
- caches DiscriminatedPayload, PointerRoleRepair and Prototype analyzer
  artifacts by source/dependency/Program semantic state;
- validates/reuses current-epoch discriminator case proposals for final stack
  recovery, so that phase decompiles only machine-prefiltered callers instead
  of all discriminator families again;
- disables C rendering in LocalLifetime analysis/application because only the
  HighFunction is consumed, and omits already-correct merge groups from its
  proposal/apply queue. The rejected run carried 22,312 such settled rows in a
  5.9 MiB proposal file.

The rejected run's final DiscriminatedPayload analysis cost 128.668s despite
finding zero stack targets; that repeated family decompilation is removed. The
replacement sources subsequently passed Ghidra's on-demand compilation and the
runtime `full-export` recorded under **Latest accepted run**. Its final stack
phase took 6.034s, the lifecycle confirmation pass made zero changes, and the
export gate passed without regressions or warnings.

## Local-lifetime and generated-layout convergence

The interrupted compiler-debt work completed and is part of the current
accepted run. `STLocalLifetimeAnalyzer` no longer treats an ordinary
symbol-less or local-to-local nominal `typed_copy` as independent evidence;
only exact parameter/global/call anchors or the same hash-intact recursive-node
identity may seed that path. `STLocalLifetimeApplier` gives split merge groups
deterministic collision-free database names and verifies the exact anchor after
a fresh decompile. The real mutation staircase applied 527, then seven, then
zero lifetimes; the final whole-program pass reports 98 already correct, 91
preserved fresh-decompile rejections, three genuine conflicts, and no mutation.

`STClassLayoutAnalyzer/Applier` now hashes the installed `StructureDB` after
Ghidra canonicalization. Legacy script-owned layouts whose old transient hash
diverged are handled by `repair_mode=surgical`: only an exact component still
carrying the class-layout marker and matching its recorded baseline can change;
unrelated fields are retained and missing target types are rejected before any
partial update. This safely refined five `CPanelTy` and nine `HelpPanelTy`
fields. The confirming pass reports 110 unchanged applicable classes, zero
updates, and zero conflicts. `STPrototypeAnalyzer` also refuses lateral
replacement of recovered source-family pointer types.

The full pipeline took `01:07:19`. It additionally applied four switch-enum and
four pointer-shape refinements, then converged. Export recompiled 196 of 5,712
bodies and reused the other 5,516 quality analyses; the receipt has zero hard
regressions and three nonblocking stage-transition warnings. The main
infrastructure debt is now dependency-aware analyzer caching: the current
semantic epoch key is deliberately safe but too coarse, so a small structural
change still reruns several broad decompiler consumers which could instead key
on their actual datatype/function dependencies.

## Exact global declarations and character-storage recovery

The latest compiler-driven fixed point is accepted. `tools/st_source_tree.py`
resolves each global's exported display name back to an exact datatype path and
emits the real declarator, including arrays. It now additionally repairs 145
invalid address-coded Ghidra global spellings by exact address, exposes 78
address-taken nonlocal labels as opaque `st_image_ADDRESS` declarations,
selects 17 otherwise ambiguous direct callees by their unique exported arity,
and gives 40 exporter-tagged stack-slot lifetimes a lexically safe `auto`
declaration. Eight direct-call ambiguities and 15 unsafe lifetime scopes remain
explicit audit rows. No semantic type or image-specific allow-list is involved.

`STGlobalDataAnalyzer` now proves the inlined C-string scan over the complete
forward machine CFG. From an exact `MOV EDI,<global>`, every path must reach
`SCASB` with AL proven zero before a call, exit, backward edge, or EDI clobber.
This catches switch cases which jump to a common scan tail and applied 48 new
character-storage facts on the first pass; the confirming pass has zero enabled
rows. Printable bytes alone remain insufficient evidence.

The exporter migrated four cached scalar-lifetime expressions damaged by an
older unbalanced-parenthesis rewrite. One callback at `0064A970` had also been
misclassified as multiplication, so the exporter discarded exactly that
exporter-owned cached body and freshly decompiled it. The honest raw indirect
call remains visible and catalogued. A one-time function-analysis schema
transition made the resulting `+1` audit delta explicit; the confirming export
passes with zero warnings. The same cache guard validates every generated
`DArrayAt<T>` arity. It refreshed `005D1380`, where the former normalizer had
captured an assignment embedded in a `while` condition through the next
semicolon; alias recovery now requires a standalone assignment statement.
That removed the corpus's final syntax error while retaining the unresolved
runtime-stride access as honest audit debt. `CONCAT`/subpiece/carry compatibility operations are
now inline C++ templates, so template commas no longer become preprocessor
arity failures.

Latest accepted state:

- run `51989204f2f3f306c556cf4ef551f67584b92210595ac8c502cc353529213d5b`;
- semantic hash `b5ccc04d4b3302db3a4dfdc519371fb1e3feefb6d21c7a3e8d4a2f371dec5ed4`;
- corpus manifest `6847961dcc13a9c6d104a63a7f88383ba13815fa70cd98c5267d4c4966029ce3`;
- 10,400 function records, 5,720 bodies, zero failed bodies, 2,737 typed vtable slots;
- export and ABI gates have zero errors and warnings;
- fully warmed `full-export` duration `00:21:24`, with 10,400/10,400 bodies and
  5,720/5,720 function-quality analyses reused;
- 64-error-per-TU compiler audit: 178/318 pass, 2,213 errors, 2,196 mapped to an
  address, zero syntax errors.

The general call-boundary/lifetime layer reduced assignment diagnostics from
1,426 to 72 and call-argument diagnostics from 1,226 to zero. The next broad
compiler queues are 888 undeclared identifiers, 354 pointer-indirection errors,
261 non-callable values, and 146 invalid operands. Prefer address-stable Ghidra
recovery where machine evidence exists; exact source-boundary repairs remain
limited to representationally equivalent pointer/scalar crossings. The 1,853
raw indirect calls still require callback/vtable ABI evidence.

## Factory constructors, copied subfields, and physical-vtable aliases

The latest accepted export supersedes the state above. `STConstructorAnalyzer`
now follows a concrete factory allocation result into ECX and through a terminal
JMP/thunk only when the allocation extent exactly matches the returned class and
no strong vtable owner disagrees. This corrected `004D0FC0` from a contaminating
`STGroupBoatC` method to `TLOEmbryoTy::TLOEmbryoTy` and recovered six constructors
without address-specific rules.

`STClassLayoutAnalyzer` transfers only width/offset geometry for independently
observed subfields contained in an exact machine-word field copy. Additions are
staged from a snapshot, so copies cannot bootstrap a cyclic layout. A complete
two-short partition may replace a dword transport field, while sliding overlaps
remain review-only union evidence. The converged corpus has 100 transferred copy
views and 84 partitioned machine words. In `STGroupBoatC::Recharge`, the former
`*(undefined2 *)((int)&field_019D + 2)` now renders as `field_019F`, and the copied
destination renders as four named-width fields. `STGroupBoatC::SetMine` similarly
recovers `field_0182/0184` and `field_02B3/02B5`; the remaining overlapping dwords
at `0x2B7` and `0x2B9` are honest packed-union debt.

Vtable ownership refinement temporarily left both `PanelTyVTable` and
`HelpPanelTyVTable` describing physical address `0079AC48`. The applier now treats
generated same-address types as aliases and carries a unanimous independently
recovered slot ABI across them. Indirect-call family collection uses exact raw and
resolved targets and automation-owned datatype category provenance; weak structural
typedefs no longer veto a recovered family. The ABI gate passes with zero errors and
warnings after accepting the already-established `PrividerTy::GetMessage(STMessage *)`
slot and removing its exact one-run transition.

Current accepted state:

- run `1863ef85371fdeb46c8c2424a305c5daf0a7e4789f076575b85c503a06eed6f6`;
- semantic hash `88a98ae17b5391a8acbe0b639320d2420cf8e114634b646ef87ad8764a67dfbc`;
- corpus manifest `5973cf7554507fd5fcdeab791a5fdb09d17626142aeae84ded9f769f4df09dc9`;
- 10,400 function records, 5,720 bodies, zero failed bodies, 2,737 typed vtable slots;
- export gate: zero hard regressions, four nonblocking quality warnings;
- post-acceptance ABI gate: zero errors and zero warnings;
- core duration `00:08:47`; export duration `00:12:29` with 9,707/10,400 function
  records reused without decompilation and 5,046/5,720 quality analyses reused.

## Fixed class arrays and exact receiver-spill lifetimes

The latest accepted export supersedes the state above. `STClassArrayAnalyzer`
now proves fixed inline arrays embedded in generated UI classes, and
`STClassLayoutAnalyzer` projects exact owner-field evidence into the proven
element record instead of leaving every indexed member as a cast. The accepted
pass recovered 13-element records with stride `0x1fb` in ten related classes;
the rule is geometric and does not contain their names or addresses.

`STLocalLifetimeAnalyzer/Applier` also handles an MSVC SEH/setjmp pattern which
spills auto-`this` through a persistent local carrying a shorter base-class
view. The value must trace to the exact unadjusted receiver through only
same-size neutral p-code, and a downstream exact named member must require the
owner layout. Fresh-decompile attachment is mandatory. Eighteen such receiver
aliases were accepted across independent classes; two unstable candidates were
rejected and rolled back. In `STTorpC::GetMessage` (`006406D0`), for example,
`local_c8` is now `STTorpC *`, so offsets `0x24b` through `0x255` render as
direct short fields rather than `*(short *)&base->field_0x...`.

Current accepted state:

- semantic hash `b7dd4d6ef688a830446a79168662d872cc5c151f0c0f2d715f8d9ca7f83d4072`;
- corpus manifest `dfff1b32e2d619a4215ad1ce246fb214c381f346674e530c240b410ac02a453f`;
- 10,400 function records, 5,720 bodies, zero failed bodies, 2,737 typed vtable slots;
- export gate: zero hard regressions and six nonblocking quality warnings;
- receiver/lifetime changes reduced `casted_generic_field` by 317,
  `undefined_type` by 34, and `anonymous_shape_type` by two;
- export reused 10,368 of 10,400 function records and regenerated only the 32
  affected bodies. The small `raw_pointer_offset` increase is confined mainly
  to newly exposed packet-buffer arithmetic and remains explicit review debt.

## Output stack lifetimes, comparison states, and biased coordinate division

The latest accepted export supersedes the state above. A review of
`STRubbishC::GetMessage` exposed three repository-wide compiler/decompiler
patterns rather than address-specific mistakes.

`STClassLayoutAnalyzer` now keeps a full-width scalar field when all competing
evidence is a contained low-offset scalar view. This recovered
`STRubbishC+0x1D5/+0x1D9/+0x1DD` as signed 32-bit fields while retaining their
intentional low-short consumers. A complete independently accessed narrow
partition still outranks a transport word, and overlapping/partial evidence
remains review-only.

`STPrototypeAnalyzer` now models a pointer to an incoming EBP slot as a new
post-call lifetime when the callee writes the complete pointee on every return
path. This preserved the entry message ABI at `0060EA30`, but recovered the
later scalar size passed to `STPlaySystemC::SaveObjData`. It also accepts an
exact full-EAX pointer boundary return when every return is fed by a trusted
pointer-producing call. Consequently `0062F940` returns `byte *`, its caller's
size local is `uint`, and `SaveObjData` has a scalar fourth argument without an
anonymous pointer-shaped contamination.

`STSwitchEnumAnalyzer` now supplements switch domains with exact machine
comparison/write domains on generated scalar class fields. It accepts direct
immediate comparisons, bounded load/compare def-use, and contiguous
`MOV field -> DEC/SUB positive immediate -> JZ/JNZ` equality chains. A field
write through a register is admitted only after a bounded exact constant
definition (`MOV`, self-`XOR/SUB`, `AND 0`, or `OR -1`). The current proposal
set contains 25 independent comparison-domain rows; the staged updates applied
without conflicts. `STRubbishC+0x1FA` is now the generated three-value
`STRubbishC_field_01FAState` (`CASE_0..CASE_2`).

Finally, `STDecompExport` folds a complete two-branch MSVC signed coordinate
division idiom to `STBiasedDiv16(value, 201|200)`. Both branches and the exact
magic/divisor relation are required; the helper preserves the original
16-bit quotient and negative-value bias rather than pretending it is ordinary
floor division. This reduced raw `0x28c1979`/`0x51eb851f` multiplier
occurrences from 511 to 219 and produced 369 readable helper calls. Remaining
occurrences primarily use unproven alias values or split the quotient/result
between different SSA lifetimes; eight are unrelated negative-multiplier scale
calculations and must not be folded by constant alone.

Current accepted state:

- run `c0b307d56a91b1452911f22fbeef16452b1f47b4ca840619d8f08995d3e89b25`;
- semantic hash `76982f60fdd65a328a929e0995e61dde20d94ba44feead0fd812518e0c55c32d`;
- corpus manifest `f3e435c54509e60165fb935a02a57084895dddc7b0c68cc550adfdd7fa7ee26c`;
- 10,400 function records, 5,720 bodies, zero failed bodies and 2,737 typed
  physical-vtable slots;
- export and ABI gates: zero errors and zero warnings;
- quality deltas across the full recovery included `anonymous_shape_type -23`,
  `casted_generic_field -64`, and `undefined_type -29`; the final incremental
  export introduced no regression;
- the full recovery/export which established the new facts took `01:25:41`;
  the final warmed export took `00:02:48` and reused all 10,400 function bodies.

## Source-bracketed static library helpers

The latest accepted export supersedes the state above. `0075FA00` exposed a
classification gap: it contains a four-stack-argument call through slot `+8`
of an IJG JPEG function table, but the generic raw-call hint described it as a
possible `__thiscall` vtable call. The function has no direct source-string
reference, yet it lies between the nearest exact `jquant1.c` anchors and all of
its callers belong to that same closed object-file interval.

`STLibraryAnalyzer` now admits this pattern generically. A helper inherits
library ownership only when the nearest exact source anchors on both sides name
the same normalized file, it has at least one direct caller, and every caller
is inside that interval or independently belongs to the same library. This is
not call-graph closure, so indirectly invoked application callbacks remain
outside. The pass recovered 96 helpers with zero conflicts. The `jquant1.c`
cluster added `0075F7D0`, `0075F9D0`, `0075FA00`, `0075FB30`, and `0075FB50`.
Their bodies are excluded from the LLM game corpus but remain recorded in
`library_functions.json` with address, call relations, signature, source
evidence, and tags.

`STDecompExport` also stopped claiming that every `raw_indirect_call` needs an
explicit receiver. Vtable slots still use receiver-aware `__thiscall`; ordinary
C function tables retain the calling convention proven by stack cleanup and
argument setup.

Current accepted state:

- run `3af397a8ad99b62a8119ee85de446470e1ef4cce6dc1d2f18fccdcd589d8f980`;
- semantic hash `b5781d678f5958c4addf367f089811c7953a2eaaaaa43d6b5cdad943f81cac67`;
- corpus manifest `9ae4850a02520eb5eb8c2e91af12effda2495f49e69a1916f37c0416407adaa2`;
- 10,400 function records, 5,624 bodies, zero failed bodies, and 2,737 typed
  vtable slots;
- export gate: zero hard regressions and four improving stage-transition
  warnings; ABI gate: zero errors and warnings;
- `raw_indirect_call -43`, `raw_pointer_offset -54`, `stack_slot_reuse -52`,
  `undefined_type -218`, and `unresolved_register_input -23` because 96 linked
  library bodies no longer pollute game-code quality statistics.

## Exact-layout semantic type reconciliation

The latest accepted export supersedes the state above. A source-tree mismatch
exposed two distinct Ghidra structures with the same `SystemClassTy` leaf name:
the semantic anchor `/SystemClassTy`, used by `006E51C0`, and the stronger but
noncanonical `/SubmarineTitans/Recovered/SystemClassTy` view selected by the
old source-tree path heuristic. This made the constructor body name `app` and
`objectLock` while the generated declaration contained `unknown_18` and
`unknown_0c`.

`STTypeBootstrapAnalyzer/Applier` now reconciles this class of duplicate without
an image-specific field list. It requires one unique semantic anchor, identical
complete structure/component geometry, hash-intact baselines on both views, and
only compatible generic/concrete pointer differences. Concrete pointee types
win over `void *`; same-nominal recursive pointers retain the canonical path.
A disagreeing semantic member name survives only when it is mechanically
derived from the selected pointee type (`AppClassTy * -> app`) or carries active
applier provenance. Otherwise it becomes an offset-only deterministic name.
Consequently `objectLock` is now `field_000C`, while the DArray fields, typed
vptr, `app`, and other agreeing members live on the sole canonical structure.

`STAbiRegressionGate` recognizes the retirement of an accepted legacy class
path only through the same unique-anchor, same-leaf, exact-geometry and
compatible-storage proof. A missing path without that proof remains a hard
class-vptr erasure. `tools/st_source_tree.py` independently prefers an exported
`[ST_SEMANTIC_ANCHOR]` over category naming, preventing a stale recovered path
from silently defining the public C++ record.

Current accepted state:

- run `aa7be8cea631072351cbdb06752fd356e417f76b455ea28e695bc48ae5226836`;
- semantic hash `3165427b06395bf91dcf3848364a7bef1d66e934908cc378f28beb0fdc519489`;
- corpus manifest `97e595a0f6ecce9db4ae11d8ab69b7cc0dd50f02588284f0bcd0a9922ec3561a`;
- 10,400 function records, 5,624 bodies, zero failed bodies, and 2,737 typed
  physical-vtable slots;
- export gate and ABI gate: zero errors and zero warnings after the accepted
  stage transition;
- the generated `SystemClassTy.cpp` translation unit passes the local C++17
  syntax audit with no diagnostics.

## Runtime-published record buffers and exact stack-slot provenance

The latest accepted export supersedes the state above. `0040FC40` belongs to
the recovered source path `E:\\__titans\\wlad\\Grpway3d.cpp`; this is source
provenance extracted from the binary, not evidence that an original source file
exists in the repository. The generated projection is
`src/ST.exe/source/original/wlad/Grpway3d.cpp` and contains
`st::fn_0040FC40`.

`STGlobalAggregateAnalyzer/Applier` now distinguishes a static image table from
a pointer-sized global which publishes runtime-allocated record storage. Exact
cross-function affine accesses recover a unique stride, complete non-overlapping
field partition, and an optional paired count/index global. A candidate is
rejected when the global address itself is used as an indexed image base or when
the observed cursor addresses only a sub-record. This generic rule recovered
`007F4D3C` as a pointer to a five-dword, `0x14`-byte record and `007F4D14` as its
count/index. `0040FC40` therefore renders its fixed-index writes as
`g_runtimeRecords_007F4D3C[g_runtimeRecordCount_007F4D14].field_000*` without an
address-specific rewrite.

Exporter `stack_slot_reuse` evidence is now exact value provenance. Only a full
overwrite fed through transparent `MOV`/`MOVSX`/`MOVZX` operations from a
different incoming argument slot qualifies. Arithmetic, `LEA`, and registers
used merely to address an indexed load do not propagate argument identity. This
removed the false hints on the ordinary coordinate transforms and clamps of
`param_1`, `param_2`, and `param_3` in `0040FC40`.

The remaining `&stack0xfffffec8` spelling in that function is a different
problem. The machine code calls the verified MSVC `__alloca_probe` contract and
creates a runtime-sized byte arena (`uVar15 * 5`), so there is no fixed
EBP-relative Listing local which Ghidra can safely install. It remains an
explicit `dynamic_alloca/runtime_extent_review` row in
`stack_object_proposals.tsv` and a `raw_stack_arena_materialization` source-tree
audit issue. The nearby `local_1c`, `puStack_10`, `puStack_c`, and `local_8`
values are compiler SEH frame state, not members of the runtime record.

Current accepted state:

- semantic hash `85825c1954aa70e84afb9b6b0ee81de4918eb8fc27aa50edd524c4ef6adc9a25`;
- corpus manifest `f8afc8cb96e8f1167325c02cfb7b94bdd9c1c37d68270371a47d55e0d50d44b3`;
- 10,407 function records, 5,616 bodies, zero failed bodies, and 3,192 typed
  physical-vtable slots;
- export and ABI gates: zero errors and zero warnings;
- the warmed exporter reused all 10,407 function bodies, deliberately rescanned
  all body annotations after the provenance-rule version bump, and completed as
  part of a `00:04:59` export pipeline;
- the regenerated source projection contains 5,616 functions in 321 translation
  units; its remaining 13,489 audit rows are review debt, not silent source
  fabrication.

## Nested machine-pointer safety and crash recovery

The latest accepted export supersedes the state above. A broad nested-pointer
experiment exposed an operand-model bug rather than new object geometry:
Ghidra's `Instruction.getOpObjects()` includes the base register of a memory
operand. The old machine pass could therefore read `MOV [EBX+offset],EAX` as if
operand zero defined `EBX`, carry the wrong alias through later instructions,
and propose oversized anonymous child layouts.

`STPointerShapeAnalyzer` now accepts a register operand only when its complete
rendered spelling is one standalone register. Nested member promotion still
requires the exact chain `load owner field -> retain child value -> use child as
a later memory base`, the normal minimum field evidence, and generated/manual
layout guards. A corrected read-only scan reported 432 machine nested accesses,
83 pointer-field promotions, 121 anonymous types and zero failures; the former
3,567-byte false child proposal disappeared, while new child layouts were at
most 200 bytes.

The rejected pass had also rewritten 185 pointer-parameter provenance comments
despite leaving their types equivalent. `STPointerShapeApplier` is now
idempotent for this case: an existing owned marker is retained unless the type
actually changes. Optional exact `proposed_comment`, `proposed_source`, field
comment and type-description columns exist solely for stale-baseline-checked
accepted-state repair. `STTypeLifecycleAnalyzer/Applier` can retire an
unreferenced direct Pointer/Array wrapper chain before retiring its hash-owned
anonymous base type.

After a host reboot, the interrupted pipeline was not accepted. The Ghidra
database was compared by a cached diagnostic export against the retained
accepted corpus: all 184 changed function metadata records differed only in
those 185 comments, and `types.jsonl` contained one unused derived pointer type.
Restoring the accepted comments and removing that unused derivative returned
the database to the exact accepted semantic fingerprint.

`STRecoveryLauncher` now writes bootstrap output to the ignored
`pipeline_bootstrap.log.tmp` and atomically promotes it only after the child
pipeline succeeds. A hard kill or reboot therefore preserves the last complete
machine-local bootstrap log instead of replacing it with an unaccepted prefix.

Current accepted state:

- semantic hash `d8cf2c583b3cca628fa0ac32d31b35296501673e7352af2595b6254532386f3c`;
- corpus manifest `bc31c81fe820965357669a9b4f882d53b75541bf93525a7169f01d93f6bee3d2`;
- 10,407 function records, 5,616 bodies, zero failed bodies, and 3,192 typed
  physical-vtable slots;
- export receipt `passed`, with zero hard regressions and three warnings;
- the recovery scripts compile against Ghidra 12.1.2/JDK 21, and a final
  semantic fingerprint check exactly matches the accepted receipt.

## Address-installed library callbacks and fragmented padding

The latest accepted export supersedes the state above. `STUnclaimedCodeAnalyzer`
recovered complete callback entries which Ghidra had omitted because their
addresses are installed with exact x86 `MOV [memory], imm32` instructions rather
than reached by direct `CALL`s. Several are compiler-emitted `RET 4` no-op
callbacks; others are ordinary indirect-only functions. Their identities are
real and remain in `functions/<ADDRESS>/` even when their implementations are
excluded as linked-library code.

The existing library interval rule intentionally required matching normalized
source basenames. That could not classify a callback placed at the boundary of
two JPEG object files even though both sides and every exact callback installer
belonged to `DKW_JPG`. `STLibraryAnalyzer` now keeps source provenance strict but
adds a separate module-only proof: the nearest exact anchors around the callback
must agree on library/namespace, every exact installer/direct caller/executable
non-flow owner must be independently bounded by its own nearest anchors for the
same module or already carry an independent exact classification, and the
reference must decode as the same exact memory-immediate store. It never assigns
either neighboring source filename. The accepted pass added 61 library callback
classifications (57 `DKW_JPG`, four `DKW_GPC`) with no conflicts.

Recovering tiny functions split long compiler-alignment runs into raw fragments
shorter than the normal padding-run threshold. `STDecompExport` now classifies
any fragment containing only known `00`/`90`/`CC` padding bytes as `padding`
regardless of its raw discovery kind or length. Such ranges remain represented
in `unclaimed_ranges.jsonl` with `exported=false` and no longer create noisy
`unclaimed/<START>_<END>/` directories.

Current accepted state:

- run `764a61cc55c16959d155d14a95d4d6a2a9fd7eedaf39230d417e6e7f8dcacd62`;
- semantic hash `eaca06938975d4924ae26d60827c5723b4e130b929c429e0ae6001341d3adf80`;
- corpus manifest `cd691ccf658e7f7982233f5c82f6e7647e2773f4b0e2583952f2e958af486db1`;
- 10,407 function records, 5,555 exported bodies, zero failed bodies, and 3,192
  typed physical-vtable slots;
- export receipt `passed`, with zero hard regressions and four non-blocking
  library stage-transition warnings; ABI gate errors/warnings remain zero;
- compared with the preceding corpus, raw indirect calls decreased by 43,
  raw pointer offsets by 46, unresolved register inputs by six, and undefined
  type occurrences by 197.

## Runtime bit strings and byte-inducted record members

The latest accepted export supersedes the state above. `STGlobalDataAnalyzer`
now recognizes a runtime bit-string pointer from the complete machine chain
`MOV exact_global_value -> base register -> BT/BTS/BTR/BTC [base], bitIndex`.
Automatic application requires at least three exact sites spanning two
functions. The access unit used by the x86 instruction is not treated as a C
pointee width: the neutral source storage is `byte *`. This recovered
`DAT_007F4CFC` as `g_bitset_007F4CFC : byte *` from 16 exact sites across nine
functions, with no address or class allow-list. The formerly casted accesses
now render as ordinary byte indexing. The nearby `linearIndex ^ 7` is real: it
reverses the low three bit-position bits before `>> 3` selects the byte.

`STDecompExport` also recovers an already proven structure member when Ghidra
keeps the loop induction variable in bytes. An exact expression such as
`*(int *)((int)&records->field_0004 + byteOffset)` now becomes
`STObjectAtByteOffset(records, byteOffset).field_0004` only when `records` is a
one-star pointer to one unambiguous concrete structure and the cast width equals
that named member's width. The helper is address-equivalent for every offset;
it deliberately does not invent `records[index]` until every definition proves
divisibility by the record size. This normalized 112 sites in 16 functions,
including the `RuntimeRecord_007F4D3C_0014` reads and writes shown in the
current `Grpway3d` family.

The old `*(undefined4 *)(*(int *)(param_1 + 0x1ba) + 0x1c) = 1` example belonged
to callback `0075F720`, now independently classified as statically linked
`DKW_JPG`. Its implementation is intentionally absent from the accepted
decompiler corpus and disappeared from the regenerated source tree; callers
retain only the address-stable library declaration.

Current accepted state:

- run `a59b126a2ff456ddf0b30a483d1b1f08aa42964a2a1e351a74eecd1f52095010`;
- semantic hash `85b30777b4e7846236f50c68efa495664e45729dd519a55e96d62dab6dc011cc`;
- corpus manifest `bafff15b18472b78d359a6f66c94c43ef1c82e46c0d54e8743becf606190b059`;
- 10,407 function records, 5,555 exported bodies, zero failed bodies, and 3,192
  typed physical-vtable slots;
- export receipt `passed`, with zero hard regressions and three non-blocking
  stage-transition warnings; ABI gate errors/warnings remain zero;
- generated source contains 5,555 bodies in 321 translation units; the fixed
  64-error Apple Clang audit passes 187 units and retains 1,531 errors, 1,514
  mapped to stable function addresses. The generated declaration surface and
  all 37 source-generator unit tests pass.

## Pointer-valued globals and singleton publication

The latest accepted export supersedes the state above. `STGlobalDataAnalyzer`
now separates pointer-role evidence from pointee evidence. Three exact loaded-
value dereferences across two functions, or three exact receiver sites spanning
two callers and two distinct `__thiscall` callees, prove only neutral `void *`.
A concrete `T *` requires either all-predecessor CFG propagation of an
unadjusted named method receiver into the exact global store, or a trusted
concrete-pointer function whose every RET returns the same global or null.
Calls kill volatile receiver facts, joins intersect facts, and script-owned
neutral pointers remain replaceable by stronger later evidence.

The pass typed 19 globals: 14 neutral pointer values plus concrete
`TLOFakeTy *`, `HelpStringTy *`, `SoundManagerTy *`, `SndUnderAttMenegC *`, and
`AiBossClassTy *` singletons. Downstream fixed points recovered 29 structural
methods (12 in the first method-owner wave and 17 in the second), one prototype,
eight DArray descriptor specializations, and one local SSA lifetime. Type
lifecycle removed 1,014 generated types which became unreferenced.

Current accepted state:

- run `6820bd712a048ce4e5b0294d740fe3c82bafdf4079d4384a80029686c1fe637f`;
- semantic hash `1f669587552e8e1c36194655261ec8115e211916c56b2db8bdcfc4d78e15cd67`;
- corpus manifest `0c74fa4297a743f7e423b089334381efd2f5051b4502b55046916c896d19036f`;
- 10,407 function records, 5,555 bodies, zero failed bodies, and 3,192 typed
  physical-vtable slots;
- export receipt `passed`, with zero hard regressions and six non-blocking
  warnings; ABI gate errors/warnings remain zero;
- quality deltas: `generic_data_symbol -170`, `undefined_type -176`,
  `raw_indirect_call -38`, `raw_pointer_offset -50`, and
  `casted_generic_field -38`; warning-only stage transitions include
  `anonymous_shape_type +34`, `generic_field_name +554`,
  `dynamic_array_indexing +8`, and `generic_global_aggregate +12`;
- generated source contains 5,555 bodies in 322 translation units and 13,398
  audit rows. The fixed 64-error Apple Clang audit passes 193 units and retains
  1,435 errors, 1,418 mapped to stable function addresses. All 37 generator
  tests pass.

## Count-driven stack outputs and readability regression gates

The latest accepted work used the direct local checkout; no network path or copied
project was involved. `STStackOutputArrayAnalyzer/Applier` is now a normal
pipeline pair immediately after fixed stack-object recovery. It has no ST
address/type allow-list. Its automatic proof requires the same exact
EBP-relative root to reach a callee's final scalar-pointer parameter at least
twice, a tested machine-word return count, and at least two width-stepped,
count-decrementing consumer loops. Capacity is bounded by contiguous generic
Listing locals and every manual/imported/stale overlap is protected.

The scan found 712 scalar-output calls and 440 candidate roots. One complete
proof replaced the false `DArrayTy local_34` in `00652810
AiEventClassTy::GetMessage` with `uint output_values_neg_34[8]`: 101 exact
callsites and 69 independent consumer loops. A confirming pipeline pass reports
it unchanged. The remaining 439 candidates are explicit review rows, not
silently widened heuristics.

Readability now has two independent transactional barriers:

- `STExportRegressionGate` compares critical quality kinds per function
  address. Casted call results use a canonical comment-free logical expression,
  so Ghidra wrapping and inserted `ST_CALLSITE` comments cannot fabricate a
  delta. The accepted baseline contains 1,452 expressions in 582 functions.
- `tools/st_source_tree.py` computes a per-address source profile before atomic
  promotion. Raw `code *` calls, duplicated-receiver dispatch, generic pointer
  towers/declarations, stale address-member calls, dangling qualified-address
  prefixes, invalid undefined casts, presentation failures, and boundary casts
  cannot increase at one address merely because another address improved.

The source gate caught a real attempted regression while this layer was being
built: readable `this_00->sub_005C29B0(...)` had been reclassified as a free
`st::fn_005C29B0(pointer_boundary_cast<...>(this_00), ...)`. Address-coded direct
rewriting now excludes existing `->sub_ADDRESS`/`.sub_ADDRESS` member wrappers;
all 78 focused generator tests pass.

The corpus hard gate also consumes `compile_readiness_summary.json` and requires
zero hard text blockers. This exposed runtime helpers whose standalone
`decomp.c` lacked `pseudocode_runtime.h`; runtime detection and readiness
inventory now cover `STObjectAtByteOffset`, `STRecordByteAddress`,
`STReplaceLowByte*`, `STReplaceLowWord`, `STPackTagged24`, and
`STBiasedDiv16`. The accepted corpus has zero helper files without the include.

Current accepted state:

- run `0f7cf44df4071e1b63ca594a65fd321b4a018f97fc18d659ec156682961f1ba3`;
- semantic hash `5b9cb0ca21c5a22ae7bdc6449926c6635a71c962d8cba660e88412e981f25f6b`;
- manifest `d2fdb70aff3d23363b3bbe1c3c03a0bcbdff5b075b356d0e00b3fb7d1b853006`;
- 10,407 functions, 5,555 bodies, zero failed bodies, and 3,192 typed physical
  vtable slots;
- export and ABI gates both have zero errors and zero warnings; Program semantic
  state did not change during the final export-only confirmation;
- source generation contains 5,555 bodies in 322 TUs and 12,984 audit rows;
  the fixed 64-error Apple Clang audit passes 243 TUs with 505 errors, 488
  address-mapped.

The next high-yield compiler clusters are 34 calls through values currently
declared `void`, 34 dereferences of neutral `void *`, and 34 conversions of one
`AnonShape_006D8A60_D503343B` value to `uint`. Address hot spots are `0066ACC0`
(64 capped diagnostics), `006D8A60` (36), `0064A970` (29), and `00652810`
(22, down from 26). Repair these through callback/value-role propagation and
local pointer/scalar lifetime separation in Ghidra; do not hide them with new
source-only casts.

## Raw-vtable callable and pointer/word clusters closed

The three compiler clusters named above are now closed. The final fixed audit
contains zero calls through values declared `void`, zero dereferences of
neutral `void *`, and zero diagnostics in the `006D8A60` pointer/scalar family.
This was not implemented with address/class allow-lists.

`STIndirectCallsiteAnalyzer` had been suppressing a small residual family in
`0066ACC0` because its density guard counted every dispatch in the function,
including calls already covered by physical slots. It now counts only fallback
rows which remain after same-pass physical promotion. Twenty exact, unadjusted,
two-word calls recover one physical `AnonReceiver_0064A970VTable::slot_20` ABI;
seven sparse uses remain address-local overrides for slots `10`, `14`, `1C`,
`24`, `28`, and `2C`. The initial apply changed eight targets and the confirming
pass is stable at `applied=0`, `unchanged=288`, conflicts zero.

When one exact callsite ABI deliberately retains a neutral `undefined4`
parameter but the source argument is a pointer, `tools/st_source_tree.py` now
emits `machine_word_boundary_cast` at that boundary and records an
`exact_indirect_argument_boundary` audit row. The recovered prototype remains
neutral; the cast expresses only the original 32-bit x86 transport.

Current accepted state:

- run `b5d378b5465f4c62fc65ef612e22ea35ff7ce3bf21ebbb840586444d2bc9a587`;
- semantic hash `bfd44643f2e5256a9d5836adcbb3b547e17dbf6a8d41f24358ff514c2e258237`;
- manifest `79df375cf2f9f1a65879b306993696c6d6ec1334af4404cf1b98a684145283cc`;
- 10,407 function records, 5,555 bodies, zero failed bodies, and 3,192 typed
  physical-vtable slots;
- export/ABI gates: zero errors and zero warnings;
- generated source: 5,555 bodies, 322 TUs, 13,039 audit rows; 82/82 focused
  generator tests pass;
- fixed Apple Clang audit: 244/322 TUs pass, 450 errors remain, 436 mapped to
  stable function addresses.
