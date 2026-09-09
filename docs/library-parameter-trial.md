# Shared pointer-storage parameter trials

## Domain-bounded control

```sh
caffeinate -dims docker/run.sh library-parameter-trial \
  LIBRARY_OURLIB_SAPP pointer-cells
```

The optional `pointer-cells` mode selects only already proposed, independently
proved `address_of_pointer_storage` arguments whose complete first-level
accesses are offset-zero dwords. It does not select addresses, nominal types,
or compiler diagnostics. Every ordinary protection, complete callee proof and
recorded-caller requirement still runs before selection. `all` remains the
default.

The mode is sealed in the plan and independently replayed. Other safe domain
proposals become `deferred_domain` rows, not accepted declarations or rejected
evidence. All proofs, transports and the **full original caller inspection**
remain in the control. A subsequent private-local trial inherits the exact
sealed domain; it cannot silently reintroduce deferred parameter changes.
This partitions an experiment, not Q-066's completion criteria: the other
proved contradictions still require their own coupled acceptance.

The first pointer-cell preflight changes only the first parameter of
`006B98C0` and `006B9910` to the independently proved opaque address domain.
Both node-address parameters remain visible as deferred proposals. The same
54-function boundary passes declaration/type, ABI-fixture, exact-anchor and
per-address readability controls **without any private-local changes**.
Its candidate fingerprint is
`77d722c3f1d85de8f22db8430dea7d0c111c26da6de8aceb7595b90e9c431de2`;
this is a rollback-only experiment, not the accepted Program.

Compilation must cover both parts of that boundary: 22 game bodies and 32
library bodies. The latter include the original 26-member SAPP selection plus
six affected callers outside it (one SAPP, two DDX and three SND bodies).
Those callers are inspection/acceptance controls, not expanded mutation or
startup-library membership. A successful whole-game compile alone cannot
accept this parameter change.

`affected_compiler_coverage.tsv` partitions the complete sealed inspection
against both genuine phase corpora. It rejects missing/duplicate functions,
changed or ambiguous `LIBRARY_*` ownership and omitted selection members.
The associated JSON binds the plan, selection, trial and phase manifests; its
status is explicitly `partitioned_not_compiled` until separate compiler controls
cover every retained library body. Current signatures cannot supply ownership.

## Saved-clone control

After the complete game and affected-library compiler controls pass:

```sh
caffeinate -dims docker/run.sh library-parameter-apply-trial \
  LIBRARY_OURLIB_SAPP .st-local/library-parameter-source-trial.CONTROL
```

This command derives a new clone-only promotion from independently replayed
controls, binds the complete phase/source/compiler/proof inputs and raw tool
hashes, and hydrates a fresh project from the verified packed checkpoint.
`STLibraryParameterApplier` refuses the authoritative project: both the actual
Ghidra project locator and name must match the dedicated promoted clone under
`proj/parameter-trials/`.

Before persistent mutation it runs the ordinary rollback probe again. Its
entire manifest and before/after/ABI artifacts must exactly reproduce the
compiler-tested candidate. Only then are the same protected, machine-derived
parameter changes applied in a new transaction. The ABI gate is repeated and
the whole-Program fingerprint must equal the proved candidate before commit.
The runner requires an actual successful save, reopens the clone read-only,
checks the fingerprint again, and verifies unchanged authoritative project
bytes. A missing report, stale input, different project or changed candidate
cannot be accepted as a saved clone.

The command changes only its temporary project. It does not publish a Program
snapshot, update the accepted corpus/source, install a provider, or override
the existing return-only epoch capsule. Live application requires a separate
explicit promotion and a composed accepted-transition protocol.

The two-parameter candidate has passed this saved/reopened clone test with
the exact preflight semantic fingerprint `77d722c3...`. The fresh rollback
manifest is byte-identical to the complete source trial. The ABI gate passes
again before commit. A real read-only invocation on the authoritative project
is refused before creating application output, with all project bytes unchanged.
Validation includes 137 compiled Java sources, actual loading of 120 scripts /
17 helpers and 685 container tests. The authoritative Program remains `c4cb73...`.

### Preserve predecessor proofs before composing acceptance

`tools/st_library_parameter_history.py` retains the complete saved-clone control
with its original verification code and input epoch. This is necessary before
changing the live Program or the library epoch readers: old compiler controls
must not acquire today's producer hashes merely to pass a stale-input check.

The `capture` command takes `--scope`, `--promotion`, `--applied`, `--reopened`
and a fresh ignored `--archive`. It first replays the full compiler and
saved/reopened-clone checks. Its deterministic compressed archive includes the
actual input payloads, source-resolution inventory, verifier dependencies and
the accepted predecessor receipt/source/snapshot metadata. Original binaries,
live project databases and machine configuration are not proof inputs.

`replay --archive <archive> --output <fresh-ignored-directory>` extracts those
inputs into disposable container-local storage and runs the retained verifier
in a separate interpreter. Every payload digest, complete game/library control,
clone result and predecessor capsule must reproduce. A missing input, changed
tool, escaping path or extra archive member refuses the replay. The archive,
inventory and full result/failure log remain local; the expanded duplicate is
removed by default (`--keep-tree` retains it for inspection).

Real negative replays caught missing packed-snapshot metadata and an original
trial's semantic fingerprint: their legacy readers bypass the shared cache.
Capture therefore observes actual Python file-open reads with pre/post content
checks, in addition to the shared cache and accepted-epoch schema inputs. It
does not maintain a growing list of individual missing trial files.
A successful historical replay is **not** live application, a successor
acceptance capsule, or Windows provider acceptance.

The complete real replay passes with 107,725 retained files / 36,044 directories
in a roughly 131 MiB deterministic archive. It reproduces the saved candidate
`77d722c3...` and accepted predecessor `c4cb73...`, including all original game
and library compiler controls. All 694 container contracts pass. No live
Program, accepted receipt, source payload or frozen baseline changes in this
step. The two rejected incomplete archives remain diagnostic attempts only.

## Guarded live successor (explicit authorization required)

The live path is a separate command; it does not change the rollback-only
contract of `library-parameter-trial`. It must not be used to bypass a permission
refusal. After explicit authority to persist the exact candidate:

```sh
caffeinate -dims docker/run.sh library-parameter-apply LIBRARY_OURLIB_SAPP \
  .st-local/parameter-history.tar.gz
```

The command replays the historical controls, binds their exact plan/trial
payload to the current live applier and publisher, and requires the actual
configured project under `proj/`. The ordinary clone entry still refuses that
project; the new live entry refuses clones. Both entries share the same exact
fresh rollback/ABI/fingerprint/commit checks. The runner checks actual saving
and read-only reopening. Its status is `saved_live_candidate_unpublished`, not
accepted source or provider readiness.

After the ordinary ABI/export/readability gates, source generation, complete
warning-inclusive game compile and snapshot verify/publication, use:

```sh
docker/run.sh library-parameter-accept LIBRARY_OURLIB_SAPP \
  .st-local/library-parameter-live.RESULT \
  .st-local/new-game-compile .st-local/prior-game-compile
```

The publisher independently replays the complete historical proofs again,
rechecks the current strict all-Program parameter delta, exact saved candidate,
full game acceptance and packed checkpoint. Only the three accepted
receipt/source-manifest/snapshot-metadata payloads may have advanced; every
other bound tool and proof must remain exact. The predecessor byte hashes for
those three files still have to match the historical archive.

`accepted_declaration_epoch.json` continues the immutable predecessor capsule;
it does not overwrite `accepted_return_epoch.json` or the frozen compiler debt.
Later declaration predecessors are retained under their content hash. The
small `st_library_epoch_chain.py` consumption contract verifies that ancestry,
exact parameter/signature transitions and the current receipt/source/snapshot.
The historical return reader is deliberately unchanged. Library view and
breakpoint consumers switch to the chain reader only after the first successor
is accepted, then rebuild through their normal writers/gates. That wiring is
now installed; it preserves the mode-bound game producer while invalidating
the library producer's complete transitive closure.

Current validation: 138 Java sources compile, 121 scripts / 17 helpers load,
and 704 container contracts pass. The refactored common applier also reproduces
the complete saved/reopened clone candidate. The read-only live-promotion
preparation passes and binds 329 exact inputs. A real `-readOnly` wrong-project
test rejects the live entry before output/mutation, retaining all clone bytes.
The initial live invocation required separate persistence authorization before
Ghidra could launch. After the user's authorization, the live application,
actual save and reopen reproduce the exact candidate `77d722c3...`. The
accepted game export/ABI gates report zero errors/warnings; all 328 game TUs
compile with zero errors and the same 1,477 existing warnings. The strict
per-address compiler gate and packed snapshot reimport pass.

The composed capsule has status `accepted_parameter_transition`, with corpus
`d0efed2ac742e75c450289527769023715e2aab9012e7294ba0d4da9b082035c`
and source `d990d98e2a6676452c8d8e2980b175443041580e09f756ca41d88c97de5bb9ce`.
Only the two previously proved ordinal-0 pointer-cell boundaries change to
neutral `void *`; this does not turn them into unbounded `void **` arrays.
The old return capsule/frozen controls remain intact and the historical
verifier/payload replay is independent. Q-066 and provider acceptance remain
open; six SAPP errors remain in the coupled control.

## Full game compiler control

When the **parameter-only** preflight already passes, use its actual sealed
staging directory with:

```sh
caffeinate -dims docker/run.sh library-parameter-source-trial \
  LIBRARY_OURLIB_SAPP .st-local/library-parameter-trial.CONTROL
```

This control independently replays the preflight, keeps its exact domain and
proposal set, and requires the full-source candidate Program fingerprint to
match that same passing experiment. It does not run the private-local planner
or generate empty substitute private proofs. Both source-control facades share
`STLibrarySourceControl` for isolated exports and exact failure-time High/CFG
capture, while retaining their distinct parameter/private mutation paths.
The underlying corpus-seal schema retains its historical private-source name;
it binds the actual parameter plan and controller, not a claim of private types.

After the coupled private-local proof, run the separate rollback-only control:

```sh
caffeinate -dims docker/run.sh library-private-source-trial \
  LIBRARY_OURLIB_SAPP .st-local/library-parameter-trial.CONTROL
```

This is not a persistent applier. It seals the complete accepted corpus, takes
real isolated copies, and invokes the ordinary exporter and export regression
gate before and after the exact candidate inside the same rollback transaction.
Each phase has its own genuine semantic Program/export receipt. The original
corpus is rehashed after both exports; the enclosing trial also checks the
restored Program fingerprint and unchanged project-file bytes.

The existing sole source writer then generates both complete game trees.
The before payload must reproduce every accepted game file exactly. The after
tree uses that complete before tree as its ordinary readability baseline.
Every manifest TU is compiled in both controls, with the same compiler and
unlimited warning-inclusive diagnostics. Errors must remain zero; no diagnostic
may grow at any address, including unaddressed header/driver failures.
No type repair, source cast, fabricated receipt or baseline hash migration is
performed by this adapter. Extra, missing, changed and symlinked files refuse
the control. Independent library projections are not game payloads.

`game_controls_passed` still does **not** mean ABI/provider acceptance or grant
persistence. The runner then invokes `st_library_parameter_compile.py` for
every affected library body, preserving its actual `LIBRARY_*` family. The
ordinary source writer receives each genuine phase's declarations and exact
raw/High inputs, not the original selection relabelled as a wider export.
Its original 26-member reference manifest remains intact; a separate
`shared_boundary_control` manifest records all 32 library inputs and their
owners. The game compiler's complete source and diagnostic artifacts are sealed
and rechecked before this stage starts.

The original selection must reproduce its accepted diagnostic multiset;
all affected bodies must have nonincreasing per-address errors, warnings and
readability, with unchanged physical/global/runtime declarations. The extra
caller TUs get explicit before/after controls rather than being omitted.
No provider, public ABI or persistent application is accepted by this gate.
All controls and failures remain in ignored local staging.

### Reverify a completed control

```sh
docker/run.sh shell -c 'python3 /workspace/tools/st_library_parameter_control.py \
  --repo /workspace --scope /workspace/recovery/ST.exe/libraries/OURLIB/SAPP \
  --stage /workspace/.st-local/library-parameter-source-trial.CONTROL'
```

This verifier starts no Ghidra process, source generation or compiler. It
replays the original machine/phase proofs, complete game compiler artifacts,
affected-library coverage, each source payload, actual per-phase Program
identity and library ownership. It then rechecks the frozen original-selection
diagnostics, all additional callers, per-address diagnostic/readability
nonincrease and unchanged physical/global/runtime declarations. The coverage
ledger is deterministically replayed by the underlying phase verifier.

Rehashing a report does not authorize a missing caller, a different owner or
new diagnostics. Failed/stale gates and any provider/ABI/persistence claim are
refused. `compiler_controls_verified` is deliberately not a promotion token;
a later persistent applier must still bind and reproduce the exact candidate.

### Complete pointer-cell result

Both 328-TU game controls compile with zero errors and the same 1,711 warnings.
Unlike the ordinary accepted game audit (1,477 warnings), this trial also
retains writable-string warnings; counts from these different flag sets must
not be presented as a candidate regression.

The complete 32-library-body control has 108 -> 104 errors and 74 -> 74 warnings,
with per-address diagnostic/readability nonincrease. The original 26 SAPP
bodies reproduce the frozen eight-error control and improve to six; the six
extra library callers account for the remaining 100 -> 98 errors. This is a
passed comparison, not a clean library build. No candidate Program is saved.

The first compiler attempt failed before compilation: High/INT3 evidence
covered all 54 inspected functions, but its machine reader covered only the
original selection. The input projection now retains the complete verified
boundary and the exact phase's parameter declarations. It never invents an
EvidenceAnalyzer receipt or widens the mutation selection.

A completed game phase can continue after a compiler-consumer-only correction
with `st_library_parameter_compile.py --resume-tools <retained-tools-tree>`.
The retained and current transitive closures must differ in that consumer
alone. Every other proof, source input, trial fingerprint, generated payload
and compiler report replays unchanged; the old source binding is retained,
not relabelled as a new export. A changed shared proof/writer dependency, stale
phase, different continuation or already completed library gate refuses this
path. The separate continuation binding explicitly records both consumer
identities. No Ghidra run, source-game regeneration or game recompile occurs.

The first full-corpus control rejects the previously structurally passing
private candidate. The before export reuses all 10,407 function records and
exactly retains the accepted manifest. The candidate refreshes 31 records / 22
game bodies, then fails one hard export gate: `raw_pointer_offset` grows from
0 to 1 at each of `006C1BA0` and `006C1F90`. Both functions were already in
the 54-function trial; the narrower raw-source metrics had missed this spelling.
The cause is a `short *` view inherited from the adjacent `006A5E90` call after
the list-helper parameter becomes opaque. Four-byte field accesses then use
short-scaled raw arithmetic. A lower generic-declaration total does not offset
this per-address loss. The candidate also retains two aggregate warnings:
raw offsets 1,103 -> 1,105, undefined occurrences 14,577 -> 14,582.

The rejected candidate's semantic fingerprint is
`0ad2254f9399b52f7701dd2870108e6209f3329df23a83075667b1bfe4d81f6a`;
it is **not** the accepted Program. The trial restores the accepted fingerprint
and project bytes. No candidate source generation or compile acceptance follows
a failed export receipt. Neither the accepted corpus nor the 19-error SAPP
baseline changes.

To inspect this class of propagation failure without applying anything:

```sh
caffeinate -dims docker/run.sh library-trial-frontier \
  LIBRARY_OURLIB_SAPP .st-local/library-private-source-trial.REJECTED
```

The discovery tool derives every increased nonincreasing quality family from
the rejected export against the current accepted corpus. Adjacent scalar-pointer
declarations, their recorded callers and two ordinary outgoing call hops
(with exact recorded thunk identities) become read-only inspection requirements.
Every remaining outgoing edge is an explicit frontier, not a closure claim.
The existing machine exporter checks the current Program and original library
selection; no scope entry, nominal type or compiler message grants mutation.
Even an old failed trial may serve as a discovery queue, but every subsequent
proof must use newly bound machine facts from the accepted Program.

The current replay finds five regressed diagnostic roots and inspects 1,763
functions without decompilation or Program changes. It retains exactly the
original 26 selected SAPP members. The large caller set is inspection only,
not permission for mass type propagation or a new library export selection.
In particular, the new machine facts show the adjacent narrow-pointer wrapper
forwarding its incoming word unchanged through a debug-allocation cleanup
chain; the wrapper itself performs no short-width access. This is a lead for
an independent opaque/prefix proof, not automatic acceptance of `void *` or
any inferred node structure.

The full-source failure path now retains the exact rejected candidate's High
graph before rollback and seals all isolated export files even when the gate
throws. This supports the narrower function-private recursive-prefix probe
described in [library-private-prefixes.md](library-private-prefixes.md). It
does not permit accepting the failed receipt or changing the neighboring
cleanup function's public type without independent proof.

Validation for this control layer: 506 public tests, compilation of all 128
Java sources and actual provider loading of 114 scripts / 14 helpers. The
full rollback experiment exercises the real export refusal; the subsequent
read-only frontier independently replays its complete plan/machine bindings.
The accepted game still passes its exact 339-file reuse check. No successful
candidate compile or new Program/snapshot publication is claimed.

Run the diagnostic-rooted, **rollback-only** Q-066 probe:

```sh
caffeinate -dims docker/run.sh library-parameter-trial LIBRARY_OURLIB_SAPP
```

This command stages a derived plan, decompiles both sides of a temporary
transaction, runs the existing ABI fixture gate and restores the exact Program
fingerprint. The outer runner requires unchanged project-file bytes. No
parameter applier or promotion is provided. Structural success is not a
compiler/provider receipt.

## Machine evidence is not a public array contract

`st_x86_parameter_domains.py` follows path-sensitive entry-word identities over
complete call-free CFGs. Exact whole-register copies retain identity; full
overwrites kill it. Partial writes, scalar/arithmetic domains, reused incoming
slots, post-alias-write reloads, calls and unknown effects remain review. A
memory destination never redefines its base register. A scalar branch cannot
vanish at a CFG join. EAX forwarding at RET is recorded, not used to infer a
new return ABI.

A dereferenced load proves an address-bearing word. An exact store of an
independently dereferenced word is another pointer-storage seed. Only then may
an exact load/store chain carry that role back to another incoming word.
Competing scalar/partial/unknown stores cancel the coupled family. Geometry,
names, current nominal types and `USER_DEFINED` do not establish this role.

These facts license a rollback hypothesis, not an unbounded C array type.
The probe uses only an existing neutral `void *` boundary and creates no
datatype. Earlier `void **` hypotheses are now explicitly refused, including
stale proposals supplied directly to the Java trial. One pointer-bearing word
does not prove that every following word in its containing object also holds
a pointer. Its evidence is retained as a private-cell obligation, not published
as a pointer-array parameter. The trial must expose unwanted propagation in
callers.

All recorded direct callsites and containing machine bodies are inspected.
Non-call references, missing callers, custom/variadic/thunk signatures and
protected declarations refuse candidates. A nonzero immediate becomes an
image-address witness only when every independently proved first-level callee
access fits one readable non-executable image block, writable for stores.
Other caller origins remain explicitly unknown.

## Shared controls

The Java parameter probe shares transaction, declaration dump, physical-type,
trap and fingerprint controls with `STLibraryReturnTrial`. Python shares
whole-Program coverage, fresh body controls and exact High call/return anchors.
Only the exact proposed parameter types may change: names, storage, returns,
locals, ownership and unrelated declarations remain unchanged.
`Parameter.getSource()` is the parameter symbol/name source, not a separate
datatype-source flag; datatype application must not fabricate a name change.

Plans bind producer bytes/dependencies, accepted Program, machine files and
image map. Stale plans fail before the trial. Readability rejection is reported
after the remaining structural checks; it still fails the command and cannot
authorize persistence. Full controls and `parameter_gate.json` remain in
ignored `.st-local/library-parameter-trial.*/`. Frozen debt is never replaced.

## Current result and next boundary

The scan inspects 36 incoming words. Four coupled hypotheses cover two helpers,
47 callsites and 54 decompiled functions per control. The 94 caller transport
rows retain 77 unresolved origins, seven stack addresses, six image addresses
and four stack-word values. This is recorded-site coverage, not a complete
caller-domain proof.

The isolated scalar-to-pointer change in `006B9910` was rejected: two generic
locals and invalid pointer/word assignments appeared inside the helper.
The coupled experiment also exposed `0054EB20`: public `void **` propagation
reinterprets following count/payload words as pointer-array elements and creates
a generic copy cursor. Changing a source-generator cast is not the fix.

The accepted Program, corpus, source and packed checkpoint remain unchanged.
SAPP stays **18/26 TUs, 19 errors, 64 warnings**; Q-066 is not complete.

Validation: 431 public tests and all 126 Java sources compile/pass; the real
Ghidra provider executes both controls and confirms the exact rollback. The
final rejection lists both affected addresses after all remaining structural
checks. The outgoing-effect replay keeps every prior table unchanged (only its
producer binding changes), and the accepted 339-file game tree passes its
receipt/producer/input/digest reuse check. No fresh game compile is claimed for
the rejected candidate.

Next, keep heterogeneous node boundaries neutral and prove a **private exact
link-slot/prefix view** inside the helper, without propagating a pointer-array
interpretation into caller count/copy lifetimes. A safe candidate then needs
complete shared game/source compiler controls as well as the 26 library TUs,
before persistent application or a composed acceptance epoch.

## Opaque-boundary control

The subsequent four-parameter `void *` control also **fails** the existing
per-address readability gate. It is not accepted merely because it avoids the
pointer-array error. All 54 functions and 10,407 declarations were inspected;
the ABI fixture gate passed and both the semantic Program and project-file
bytes were restored. No compiler or persistence acceptance follows.

The six affected addresses separate three additional obligations:

- `006B9910`: the two private traversal cursors become `undefined4 *`; their
  exact offset-zero word-cell accesses need a private view, not a stronger
  public parameter type.
- `006E3DD0`, `006E53A0`, `006E5970`, `006E5C70`: address-only stack words become
  `undefined1[4]`. Recover only the exact local cell footprint and its complete
  call/escape use; keep the following count/payload words separate.
- `0054EB20`: the payload-copy cursors lose an inherited `int *` and become
  `undefined4 *`. The machine uses paired `REP MOVSD` / `REP MOVSB`; this is a
  byte-copy lifetime, not another linked-node or pointer-array type.

Do not suppress those findings or persist the parameter-only candidate.
The next coupled trial must independently prove the private cells and byte
cursors, preserve protected local storage, and require fresh-decompile
reattachment before repeating the unchanged gates. The two opaque-boundary
controls reproduce the same rejection; the accepted SAPP debt remains
18/26 TUs, 19 errors and 64 warnings.

## Coupled private-local probe

```sh
caffeinate -dims docker/run.sh library-private-parameter-trial \
  LIBRARY_OURLIB_SAPP .st-local/library-parameter-trial.CONTROL
```

Replace `CONTROL` with the actual sealed, structurally verified and
readability-rejected opaque control. The planner replays that control and
derives all private candidates; it accepts no hand-maintained address list.
Plans bind the control, exact machine files, Program and transitive producer.
All artifacts stay under ignored `.st-local/`.

The private-word proof requires closed offset-zero four-byte loads/stores,
independently proved incoming address roles, complete transparent SSA joins,
and no scalar use, partial transport, external root, or call/return escape.
An unrooted cycle of loads cannot prove itself. The byte-cursor proof requires
one homogeneous source/destination role through physical paired `REP MOVSD`
and `REP MOVSB`, exact advances and complete def-use. It licenses byte storage,
not a semantic array or containing record.

Candidate names derive from machine anchor/register/kind. Machine definitions
and Ghidra symbol-mapping points are recorded separately: a branch-associated
SSA copy is not itself a register definition. Register/hash probes never
replace pre-existing Listing locals. The separate stack-cell proof below may
refine only one exact DEFAULT undefined word. Every attempted local must reappear with the exact
type at the required anchor in a fresh decompile; merely persisting its name
does not count. Failure aborts the coupled transaction and compares the
restored semantic fingerprint, in addition to the runner's project-byte guard.

The first private-symbol control exposed a real mapping limitation: Ghidra
retained the names of the two traversal cursors but ignored their types and
reported `Unable to use type for symbol`. Its
[late dynamic mapping implementation](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.2_build/Ghidra/Features/Decompiler/src/decompile/cpp/funcdata_varnode.cc#L1273)
explicitly permits that name-only mapping. A physical register local at the
raw load point can likewise become an unattached declaration after SSA
normalization. Neither outcome is an applied repair. The probe therefore
requires fresh attachment rather than trusting a database type assignment.

These controls do not change the accepted Program, game corpus, generated
source or frozen SAPP debt. The four address-only stack-cell obligations and
complete shared compiler/provider acceptance are still separate work.

The refined control uses the existing High register mapping for byte cursors
and a uniquely replayable **normalized, pre-type-recovery LOAD hash** for
private word cells. It does not bind a type to an arbitrary register lifetime
or trust a name-only late hash. Five locals now reattach: three byte cursors
and two word-cell cursors. A sixth initial candidate has no independently
matched physical definition and is not applied.

The whole coupled candidate is still rejected at `006E3DD0`, `006E53A0`,
`006E5970`, and `006E5C70`. The complete declaration/physical-type/ABI checks
pass, but address-only stack cells still become generic arrays. No private
candidate is persisted and no new compiler acceptance is claimed. The next
proof must separate exact stack-cell contents/extent from neighboring count
and payload storage, and resolve every actual call/escape at that root.

## Complete private stack-cell control

The coupled probe now includes `stack_cells.tsv` and `stack_switches.tsv`.
Four address-only DEFAULT stack objects are independently proved as one
pointer-bearing machine word each, not as pointer arrays or public records.
Every High address root must match a physical `LEA`, and every use must be an
exact argument to a closed first-word pointer-cell or zero-word helper. Direct
scalar/partial accesses, adjusted addresses, unknown escapes, ambiguous joins,
ESP-indexed aliases and all concrete/protected/overlapping locals refuse the
whole proposal. Neighboring count and payload words remain unchanged.

The outgoing-argument proof distinguishes exact fixed-address image cells
from stack storage using the accepted Program memory map. Intervening local
stores are transparent only when complete machine stack coordinates put their
full span outside the outgoing argument range. Closed recursive frame contracts
prove only balanced stack/EBP preservation if the call returns; they do not
recursively infer a return type. Unknown calls or conflicting joins destroy the
coordinates.

Two byte-remapped switches previously prevented a complete stack-coordinate
proof. Their unsigned bound, unique predecessor slice, zero-extended selector,
all selector bytes and every selected target word now establish the complete
in-function edge set. Existing jump references are checked against that set,
not used as completeness evidence. The exact used corpus byte files are bound
in the plan, and Java independently rereads their immutable Program spans
before mutating anything. No switch override is installed.

Ghidra preserves the DEFAULT source of an existing local's name when its type
changes. The gate therefore requires that unchanged name provenance, the exact
four-byte stack storage, and the fresh `void *` declaration/complete PTRSUB
name family. It does not invent an ANALYSIS name merely to label a type change.

The complete four-parameter/nine-private-local control now passes structural,
whole-declaration, physical-type, ABI-fixture, call/return-anchor and per-address
readability checks over the 54-function boundary. The four former stack-array
regressions are gone. The trial still rolls back and explicitly reports
`abi_accepted=false`, `compiler_checked=false`: full shared game/library source
controls remain mandatory before any persistent promotion. Accepted SAPP debt
is still 19 errors / 64 warnings, and no `.lib` archive is claimed.

This checkpoint passes 492 public tests, all 127 Java sources, and actual
Ghidra provider execution. A confirming run reproduces all 122 before/after
payloads and the exact candidate semantic fingerprint
`0ad2254f9399b52f7701dd2870108e6209f3329df23a83075667b1bfe4d81f6a`;
both runs restore the accepted Program and exact project bytes. This candidate
fingerprint is not a published checkpoint. The accepted 339-file source inventory remains
byte-identical and reusable; no accepted Program/corpus/source was regenerated.

Validation for this tooling checkpoint: 467 public tests, compilation of all
127 Java sources, actual Ghidra execution, exact semantic/project-byte rollback,
and two byte-identical before/after trial payloads. The final private gate
also rechecks the fresh SSA domains before reporting the four caller
regressions. The accepted 339-file game source inventory remains reusable with
its existing receipt and producer/input digests. No accepted source or packed
Program was regenerated for this rejected experiment.
