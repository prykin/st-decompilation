# Machine-derived library return trial

Shared transaction/declaration/rollback machinery also supports the independent
[parameter trial](library-parameter-trial.md). Its proof and exact allowed
delta differ; parameter trials cannot consume a return promotion or pass the
return-only persistent applier.

This is the first Q-066 acceptance layer. It does not infer a class, enum or
pointer from an existing manual declaration. `USER_DEFINED` is protection, not
evidence; a protected contradiction must have an exact reviewed transition
before replacement. New inferred declarations use machine evidence and
`ANALYSIS`, not hand-authored game types.

```sh
caffeinate -dims docker/run.sh library-return-trial LIBRARY_OURLIB_SAPP
```

The command derives proposals from the verified Q-065 facts, fresh-decompiles
both controls in Ghidra, and **rolls the prototype changes back**. It then uses
the existing `LibraryReferenceGenerator` and pinned ILP32 compiler to compare
all selected translation units. Nothing is applied persistently by this command.

## Exact inference rule

The rule requires a contiguous frame-based wrapper with one direct call and
unchanged EAX/x87 after that call. The callee must have a closed, call-free and
x87-free reachable CFG whose every return defines a full EAX constant. Every
recorded direct caller of the wrapper must immediately test the full EAX word;
missing, computed, partial-width or non-call incoming references reject automatic
application. No current callee prototype is consulted to prove the return.

Stack cleanup is revalidated from machine returns too: caller-side `ADD ESP`
requires zero callee cleanup; a missing caller adjustment requires unanimous
callee `RET n` equal to the exact pushed-byte count. This shared wrapper
extension does not admit recursive pointer-role findings into this existing
constant-EAX mutation rule.

`uint` is used as a neutral representation of those 32 bits, not a claim that
the original API returned a nonnegative number. Existing concrete return
domains, custom storage and variadic ABIs remain outside this rule. Wrapper
addresses, class names and filenames are not embedded in the implementation.

## Regression barriers

1. The proposal is recomputed from the receipt-bound machine/caller facts.
   Changing a row, a tool or the accepted Program invalidates it.
2. Ghidra captures declarations for the whole Program before and after the
   trial. Only the proposed return type/source/storage may change. Parameter
   and local storage, calling convention, names, ownership, noreturn, varargs,
   physical types and every unrelated declaration must remain unchanged.
3. The existing `STAbiRegressionGate` runs against the accepted baseline and
   unchanged policy. Its failure rolls the trial back; the new gate does not
   replace or weaken existing fixtures.
4. The original semantic Program fingerprint must return after rollback.
   The outer runner also verifies unchanged project-file bytes.
5. Fresh pre-trial bodies must equal the accepted Q-064 projection. Every
   unaffected body stays byte-identical. Call/return anchors and direct targets
   cannot disappear. INT3 continuation and storage-view proofs are recomputed.
6. The source generator uses the same physical declarations and renderer in
   both controls. It adds no repair casts, semantic types or stub definitions.
   Inputs are content-addressed so temporary run names do not enter source
   provenance. The accepted game and library source roots are not overwritten.
7. Every TU is compiled with the same compiler, flags and unlimited diagnostic
   count, including warnings. The before control must reproduce the accepted
   library diagnostics. Errors and warnings may not increase at any function,
    and an old error cannot be traded for a new diagnostic family.
    Report hashes bind every diagnostic/member table; replay independently
    recounts totals and confirms the exact TU coverage and compile status.
8. Per-address source readability may not worsen: generic declarations,
   pointer towers, new boundary casts, raw indirect calls and unresolved
   register spellings are checked by the existing source metrics.

A fresh application through `STLibraryReturnApplier` additionally requires the
exact passed compiler promotion and must reproduce the trial's complete before/
after declarations, selected bodies and candidate semantic fingerprint. The
write transaction is committed only after these checks and the existing ABI
gate pass. A failed trial or stale promotion cannot authorize a write.
The promotion binds the complete generated source files, compiler reports and
inference/renderer tools, not just the text `passed` in a summary.

## Persistent-application test without changing the accepted project

After the first command prints its ignored staging directory:

```sh
caffeinate -dims docker/run.sh library-return-apply-trial LIBRARY_OURLIB_SAPP \
  .st-local/library-return-trial.REPLACE_WITH_ACTUAL_SUFFIX
```

The second command revalidates the completed trial, hydrates a **new temporary
project** from the verified packed checkpoint, applies the exact passed return
delta, saves and reopens that project. Its final fingerprint must match the
rollback trial's candidate. The authoritative project bytes, accepted source/corpus and
packed checkpoint are not changed. A stale trial fails before clone mutation.
Reports live under `.st-local/`; the temporary project is under ignored
`proj/return-trials/` because Ghidra rejects dot-prefixed project path components.
Do not substitute an arbitrary trial directory or invoke the applier against
the authoritative project before the complete acceptance workflow is ready.

A compact deterministic test record can be published and replayed with
`tools/st_library_trial_report.py publish|verify --scope <scope> --stage <trial>
--clone <clone-test>`; both roots must come from these commands. It writes only
`<scope>/return_trial_audit/`, without host paths or run timestamps. Full machine
controls remain in ignored staging; a fresh checkout regenerates them to replay
the test. This report is deliberately not a library/Program acceptance receipt.

## Boundaries

The trial driver currently requires all affected callers to belong to the
selected library source set. It rejects an affected game caller until a full
game trial control is supplied; inspection scope alone is not compilation
coverage. Shared helper output types and linked-node roles remain separate
machine-proof obligations. In particular, the routines previously described
as lock helpers perform linked-list traversal/insertion/removal; those old
names must not be used as type evidence.

This layer does not declare Q-066 complete or accept all SAPP ABIs. Persistent
changes still require the ordinary accepted export, source/compile/readability
checks, confirming pass and verified packed snapshot before final publication.

## Verified predecessor trial

`recovery/ST.exe/libraries/OURLIB/SAPP/return_trial_audit/` records one inferred
return correction, for `006E3A70`, without adding a datatype or trusting a
manually named helper. The trial checks all **10,407** Program declarations and
both controls for **26** library TUs. The existing **19 errors / 64 warnings**
remain exactly the same; this correction removes a machine/source return
contradiction which was hidden from the compiler, not those separate errors.
The fresh saved/reopened clone matched the trial candidate fingerprint. At that
trial checkpoint the accepted Program, corpus, source manifest and packed
checkpoint remained unchanged. The subsequent persistent acceptance is below;
the trial report retains its original predecessor binding.

Validation includes 281 Python tests, all 112 Java sources compiled against
Ghidra 12.1.2, the existing ABI fixtures, rollback/source/compiler/readability
checks, and a real stale-plan refusal before project creation. The negative
test also exposed and fixed a shared runner bug: logging disabled shell
fail-fast for function commands, permitting work after a failed gate. The
runner now retains fail-fast inside the logged command; the regression test
deliberately disables it in the parent shell to reproduce that original case.

## First persistent acceptance

The guarded applier has reproduced that exact candidate in the authoritative
Program and saved it successfully. Only `006E3A70`'s return becomes `/uint` in
`EAX:4`, with `ANALYSIS` provenance. Whole-Program controls retain all 10,407
function declarations except this exact return delta, and every physical type.
The ordinary export/ABI gates pass with zero errors and warnings, all 328 game
TUs compile, and the packed snapshot has been reimported and verified before
publication. No game body changed and no compiler-directed cast was introduced.
The warning-inclusive game controls both report 1,477 warnings, and their
complete diagnostic lists are byte-identical. Earlier default compile reports
omitted warnings; their zero-warning total must not be read as a warning-free
compiler run. The existing error regression gate and the additional exact
per-address warning comparison both pass.

- Program: `c4cb73b9e7eb4f9456c4aaa2f2a5d83740c050050ae22cc5bb2332da0f8b5c14`.
- Corpus: `f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`.
- Source: `a4c3990e27805101777fa48238d54985606d04449afcabf3aa58536e638a0a2f`.

Q-066 remains in progress. Library projections and their frozen compiler
baselines require an explicit accepted-transition replay, not a producer-only
hash migration, because the Program's return ABI genuinely changed.
