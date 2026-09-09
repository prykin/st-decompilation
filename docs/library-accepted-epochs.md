# Accepted library declaration transitions

Library compiler baselines belong to a particular Program. A real accepted
return-ABI change is not a producer-only metadata rebind. Keep the old debt
controls and record the exact transition instead of replacing their hashes or
resetting the compiler counters.

## Composed parameter successor

The first accepted parameter successor follows the return-only protocol below
without overwriting it. `library-parameter-apply` requires explicit authority,
replays the historical controls and commits only the exact fresh rollback
candidate in the configured live project. Actual saving and read-only reopening
are required before export/source/compiler/snapshot acceptance.
`library-parameter-accept` then independently replays the predecessor again
and publishes `accepted_declaration_epoch.json`. See
[library-parameter-trial.md](library-parameter-trial.md#guarded-live-successor-explicit-authorization-required).

The current transition changes only ordinal 0 of `006B98C0` and `006B9910`
to neutral `void *`. Accepted Program is
`77d722c3f1d85de8f22db8430dea7d0c111c26da6de8aceb7595b90e9c431de2`.
All 328 game TUs retain zero errors and 1,477 existing warnings, with strict
per-address nonincrease. The coupled 32-body library control improves from
108 to 104 errors with the same 74 warnings; the original SAPP selection
improves from eight to six errors. These are separate scopes and compiler
controls, not Windows provider or whole-library ABI acceptance.
Normal replay of the accepted SAPP projection confirms 22/26 passing TUs,
six errors and 64 warnings, with unchanged frozen baselines.

View and breakpoint consumers use `st_library_epoch_chain.py`. The neutral
chain reader validates the successor and delegates unchanged predecessor
validation to `st_library_epoch_guard.py`; it imports no trial/source writer.
The old return capsule, baseline file inventory and complete diagnostics stay
byte-identical. Only exact accepted declaration deltas are replayed in memory.
Rebuild the ordinary link/scope/reference/view/breakpoint/boundary/output writers
after publication. Their per-address gates still run; no baseline is ratcheted.
Library-only consumer wiring retains the game source producer/cache while
correctly invalidating the full library producer.

## Return-only predecessor protocol

`tools/st_library_epoch.py` captures a return-only transition **after** the
guarded applier, accepted game export, source generation, complete compilation
and verified snapshot publication. It requires the actual rollback-trial and
persistent-application directories; it cannot propose or apply a new type.

```sh
python3 tools/st_library_epoch.py --repo <repo> \
  --scope <repo>/recovery/ST.exe/libraries/OURLIB/SAPP \
  --stage <actual-return-trial-root> \
  --applied <actual-persistent-application-root> \
  --game-compile <warning-inclusive-current-game-audit> \
  --prior-game-compile <warning-inclusive-predecessor-game-audit>
```

The writer independently derives the proposals again from the predecessor
machine facts, checks the whole-Program declaration delta, matches every
persisted artifact to the passed rollback candidate, and rechecks the complete
library compiler/source controls. The accepted receipt and published packed
Program must identify that exact candidate. The game source file inventory and
both warning-inclusive compiler controls must match their bound manifests;
errors remain zero and no diagnostic may increase at any address.

The resulting `accepted_return_epoch.json` records the exact predecessor and
candidate, frozen baseline file hashes, accepted signatures, compiler control
hashes and current source/receipt/snapshot bindings. It is a record of an
accepted return-only step, **not** acceptance of the remaining library ABI and
not a general override of protected declarations.

The publishing driver and consuming guard are separate modules. Projections
bind `st_library_epoch_guard.py` and the exact accepted data; they do not import
the trial driver or boundary planner. The capsule keeps the publisher identity
as historical provenance and separately binds the current validation contract.
Changing that contract still invalidates the capsule; changing a read-only
discovery tool does not by itself change accepted return semantics or require
regenerating the game source.

The source-view and breakpoint writers use that record only to retain the old
`baseline/` directories byte-for-byte. At the comparison boundary they replay
the exact accepted declaration change in memory. This does not change a
baseline file, compiler count, warning, diagnostic family or unrelated
signature. The accepted signature must also match the fresh library reference.
The ordinary per-address compiler and readability gates still run. Missing or
stale bindings and arbitrary extra signature fields are rejected.

The consuming guard depends only on neutral artifact IO, byte inventories and
the exact capsule contract. It does not import source/view producers through
the reference writer; adding a library adapter cannot silently change the
validation contract of an already accepted return ABI. The guard's own code or
neutral dependencies still invalidate that contract and require explicit replay.

During that replay, every historical storage proof and image declaration must
still reproduce exactly. The analyzer may additionally discover new candidates:
those are excluded from the historical comparison, not retroactively applied to
its source. A missing, changed or duplicate old proof is a hard failure. Frozen
source payloads and complete diagnostics remain bound and unchanged. New views
must subsequently pass their ordinary source/compiler gates; this historical
subset check is not permission to promote them or reset a baseline.

Retention is checked against the **complete original baseline file set and
digests**, not a chain of intermediate view-manifest hashes. A producer replay
can legitimately change those intermediate hashes while retaining exactly the
same original controls. A different Program, edited count, signature, diagnostic
or additional baseline file still fails; the subsequent ordinary projection
gates are never bypassed.

For a tooling replay on the same accepted Program, run the same capture command
again after regenerating and compiling the game source. The writer verifies the
current candidate machine snapshot and reconstructs **only in memory** the exact
predecessor return declaration from the original whole-Program controls. It then
rederives the original proposal against those unchanged instructions and current
recorded callers. Candidate parameters and locals cannot be changed by this
replay. The original frozen controls and signature transition must match exactly;
they are never replaced by the current, possibly improved projection.

A different semantic candidate requires an explicit composed-transition
protocol. The current writer refuses to overwrite a previous accepted epoch
with an unrelated or second return delta. Do not work around this refusal by
deleting the capsule or editing its hashes.

Same-Program revalidation also retains the existing neutral-stack extent
comparison. A surviving error may say `undefined4[8]` where the historical
trial said `undefined4[4]`, after an independently proved REP-STOS carrier
expansion. The publisher validates the complete scoped machine snapshot,
original/projected raw inputs, source/debt digests and preceding epoch link,
then independently replays the existing span and exact argument-token proof.
The historical raw projection must equal the immutable passed candidate:
complete C bytes and complete High/token/CFG/image tables (row ordering alone
is immaterial). This avoids treating a stale linker/source binding as current
authority. Legacy four-column compiler reports omitted locations; in that
case the exact sealed historical source is recompiled on the same compiler,
and its entire diagnostic multiset must reproduce before any location is used.
Future trial reports retain line, column and location directly.
Every diagnostic must still match one-for-one after that narrow in-memory
comparison. Missing, duplicated or unrelated errors fail; both complete error
messages and the machine anchor are retained in
`compiler_control_extent_transitions`. Neither frozen control nor any error
count is rewritten. The ordinary projection verifier runs again after capture;
the publisher does not assume the new source binding while proving it.

A later exact pointer-word STORE projection may resolve an old assignment
diagnostic without changing the accepted return ABI. Revalidation records this
separately in `compiler_control_storage_transitions`: the complete historical
assignment, original/current STORE token anchor, independently replayed four-byte
view and unique exact helper statement in the sealed current source must agree.
An error which survives at that statement, a missing/duplicate proof, an unrelated
removed error or any new diagnostic is refused. The original control is retained;
this is not counter subtraction or a fresh compiler baseline. The current replay
accounts for five such resolved assignments and one surviving carrier-extent
change. That checkpoint had 14 errors / 64 warnings; no library ABI was accepted.

Terminal-word output repairs use a separate
`compiler_control_output_transitions` ledger. Each removed argument diagnostic
must match the independently replayed terminal-output recipe, the exact old and
new call token, the machine direct target and the unique current helper call.
Missing/duplicate proofs, another target/local, a surviving error at that call
or any unrelated diagnostic change refuse the replay. This never updates the
historical diagnostic file or changes a public output type.

After capture, rebuild through the ordinary `link-surface`, `library-scope`,
`library-reference`, `library-views`, `library-breakpoints`, `library-boundary`
and `library-output-effects` writers. Do not run an old trial as if it were a
proposal for the new Program, and do not promote a compiler-improved but
machine-unproved type change through this return-only path.

## Warning accounting

The default game compile audit historically omitted warning diagnostics. Its
reported zero warnings was therefore not a warning-free compiler result. The
explicit predecessor/candidate controls for the first Q-066 return repair each
contain **1,477 warnings**, with byte-identical complete diagnostic lists and
zero errors across 328 TUs. This is existing debt, not a new regression and
not a reason to reopen Q-057–Q-059. Keep warnings visible in subsequent
comparisons; do not suppress them or replace this observation with a zero total.
