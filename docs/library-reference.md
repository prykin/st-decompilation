# Scoped library reference bodies and debt audit

Q-062 follows the Q-061 selection/trust audit. It exports current Ghidra C and
instruction text for exactly the selected library members, assembles an isolated
source reference and measures compiler/ABI review debt. It does not recover or
accept those ABIs, change the Program, link an executable or reopen Q-057–Q-059.

## Run and verify

```sh
caffeinate -dims docker/run.sh library-reference LIBRARY_OURLIB_SAPP
python3 tools/st_library_reference.py verify-debt \
  --scope recovery/ST.exe/libraries/OURLIB/SAPP
```

Use `caffeinate` on macOS only. The runner requires the existing verified
`library-scope` audit; it does not refresh or silently broaden that selection.
One exact family is supported per reference root. No scope addresses are coded
into the exporter or source assembler.

`STLibraryBodyExport` runs with `-readOnly -noanalysis`, validates the semantic
Program fingerprint and each current `LIBRARY_*` tag, and decompiles each selected
entry once using a fixed default-options profile and 120-second timeout. Failure
of any member prevents publication. Both the Program modification counter and
the runner's before/after project-file hashes must remain unchanged.

The separate body manifest pins the accepted scope, Program, corpus, application
source manifest, exporter, profile and every exported file. Publication is staged
and refuses to replace a non-owned directory. Instruction bytes and local logs
are not committed. Body spelling is raw Ghidra C except trailing whitespace.
Embedded historical library-exclusion comments are retained as provenance; they
describe the application export, not absence of this separate reference body.

## Artifacts and trust boundary

| Root, below the repository | Content |
| --- | --- |
| `decomp/ST.exe/libraries/OURLIB/SAPP` | 26 address-named C/ASM pairs, current Listing/High signatures, binding and reference manifest |
| `src/ST.exe/libraries/OURLIB/SAPP` | Isolated reference C++, one function per TU, declaration headers and independent source manifest |
| `recovery/ST.exe/libraries/OURLIB/SAPP/reference_debt` | Compiler diagnostics, per-member outcomes, ABI review join, summary and manifest |
| `recovery/ST.exe/libraries/OURLIB/SAPP/source_views` | Exact adapter proofs, preserved unadapted compiler baseline, diagnostic coverage and boundary-review queue |

`tools/st_source_tree.py --library-reference <scope>` is the only source writer.
It verifies the accepted application inputs but invokes a distinct, deliberately
limited assembly path. That path resolves exact function identities, retains
Listing declarations and spells exact referenced string literals. Constructor
names cannot replace record types; ambiguous leaves and member calls are not
guessed. It adds no argument/return casts, inferred local types, fallback
prototypes, implementations or zero definitions. Missing declarations remain
explicit debt. Current datatype headers are a quarantined projection, not new
type evidence.

The library source tree is **not** included in the application CMake target or
its manifest. Normal application source promotion preserves the independent
`libraries/` subtree, whose own verifier rejects stale bindings. Library
integrity uses `reference_only`, `integrity_status=complete` and
`abi_accepted=false`; it never fabricates an application `passed` export receipt.

## Interpreting the audit

All selected TUs are checked independently, without an error cap. The Clang
ILP32/C++17/MS-extensions profile is compiler discovery, not Windows COFF/MSVC
acceptance. Default warnings are retained, including writable-string warnings.
One failing TU does not prevent checking later members. A compiler-driver failure
does prevent accepting a complete debt audit.

`diagnostics.tsv` has a stable function address and a canonical diagnostic ID;
line/column are navigation aids. Errors are separated into intrinsic assembly,
image-symbol declarations, pseudocode pieces, layout views, call boundaries and
value domains. These categories are queues, not evidence for an ABI mutation.
`members.tsv` preserves every selected member, including those that compile.

`abi_debt.tsv` joins the signature-comparison flag, signature-source protection,
Listing return/parameter storage, reachable-RET cleanup facts, unresolved CFG
exits and decompiler messages. Signature text differences are **not** themselves
ABI contradictions; both signature texts are in `members.tsv`, keyed by address.
Even a complete RET-cleanup fact proves neither full caller
consumption nor EAX/x87 value domains. All 26 member ABIs remain quarantined.

## Q-062 unadapted SAPP baseline

The accepted application snapshot is unchanged: Program
`03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`, corpus
`f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`, application
source `61783544f94bb833e902b34ef2b5c96d347db93e1dc34903319993af01ab6bdb`.

All 26 selected bodies were exported and checked. Five reference TUs compile;
21 fail, with **68 errors** and **46 writable-string warnings**. None of these
errors occurs in the accepted 328-TU game target.

| Error layer | Diagnostics | Interpretation |
| --- | ---: | --- |
| Pseudocode intrinsic assembly | 22 | Raw `swi` has no source provider yet; retain the exact machine interrupt contract |
| Image-symbol declaration | 18 | Referenced label has no declared storage record; no fabricated zero/global definition |
| Pseudocode piece assembly | 4 | Ghidra `_N_M_` views need exact storage-preserving source spelling |
| Layout-view review | 5 | Current C references gap/member views absent from emitted declarations |
| Call-boundary review | 7 | Current pointer levels or argument domains disagree |
| Value-domain review | 12 | Assignments and indirect calls retain contradictory current views |

Seven selected functions have complete CFG/RET-cleanup facts in the shadow
audit; 22 show a Listing/High signature text difference. Neither count licenses
prototype propagation. Nine source-assembly audit rows include existing type
name/duplicate-member issues and the undeclared image label. No ABI/type repair
was applied or hidden with a cast.

Validation includes 220 Python tests, all 107 Java sources compiled against
Ghidra 12.1.2/JDK 21, repeated real-snapshot byte-identical C/ASM/source/debt
generation, manifest verification and unchanged accepted input hashes. The
packed Program is unchanged; no new snapshot is necessary for this read-only
stage.

## Q-063 exact storage-view replay

```sh
caffeinate -dims docker/run.sh library-views LIBRARY_OURLIB_SAPP
python3 tools/st_library_views.py verify --scope recovery/ST.exe/libraries/OURLIB/SAPP
python3 tools/st_library_reference.py verify-debt --scope recovery/ST.exe/libraries/OURLIB/SAPP
```

Run after a current `library-reference`. `library-views` does not launch Ghidra:
it replays the separately exported Clang token, High p-code and initialized-image
facts against Q-061 instruction/raw-p-code evidence. The body manifest binds
the collector and facts. The source-view manifest binds the raw reference,
scope, analyzer, sole source generator, compatibility header and every report.
Verification recomputes all edit candidates rather than trusting an apply flag.
No address or game type is hard-coded into the rules.

The first invocation preserves the unadapted source manifest and complete debt
report under `source_views/baseline`. Repeated analysis reuses that baseline;
it never ratchets it to the improved result. A changed raw-reference binding
requires a fresh isolated baseline, not a hash update. Regenerating the plain
`library-reference` tree deliberately removes the source adapters; rerun
`library-views` to restore the proof-bound view.

### Neutral pointer-word stores

`st_library_word_stores.py` can retain the exact representation of a pointer
stored into a neutral four-byte member, without pretending that the whole field
has acquired that pointer's nominal type. Its `pointer_word_store` proof requires
the exact direct-call High result, a closed full-EAX machine copy chain, one
dword store, matching source/owner/offset markup, and a non-overlapping installed
`undefined4` member. Joins, partial-register clobbers, intervening calls,
computed producers, changed widths, concrete members and ambiguous tokens refuse
the adapter. Diagnostics do not supply any part of this evidence.

The source writer emits `STLibraryStoreWord<offset>(*owner, value)`. The helper
copies exactly four representation bytes; it introduces no numeric conversion,
field type, alignment assumption, allocator identity or return ABI. Its real
ILP32 execution test round-trips both a live pointer and null while preserving
neighboring bytes. Negative controls reject scalar inputs, crossed bounds and
64-bit pointers. This representation layer can remove a compilation obstruction,
but the proof explicitly retains owner-layout and producer-ABI review debt.

The preceding Q-066 replay proves five such stores in two selected bodies. The plain
storage-view reference has 36 errors / 64 warnings; the separate resumable-INT3
projection has **20/26 passing TUs, 14 errors / 64 warnings**. Both complete
per-address compiler gates pass. Raw C, signatures, physical fields, original
frozen baselines and accepted Program state are unchanged. The five eliminated
diagnostics are representation obstructions, not five accepted pointer fields.

### Terminal output-word transport

`st_library_word_outputs.py` derives a call adapter from the machine proof in
`st_x86_terminal_outputs.py`, not from compiler diagnostics. The leaf must have
one exact four-byte, write-only output store, null-only address tests and an
exact zero-EAX success discriminator. Only a private frame epilogue may follow
the store. Exact one-to-one wrappers may forward this contract; subsequent
memory reads, writes, calls or pointer-identity comparisons refuse it.

The caller additionally needs matching machine PUSH/LEA, High CALL/PTRSUB,
markup and an unprotected four-byte pointer local. The full non-varargs call
must retain its current word-return representation and complete argument list.
Only a complete assignment RHS with side-effect-free arguments qualifies.

The sole source writer emits `STLibraryWordOutput<Word>` around the original
callee. It calls that callee exactly once with a private word, copies exactly
four bytes back on the proved success discriminator, and leaves the old local
unchanged on failure. The scratch word is not initialized to a fabricated zero.
Earlier aliased reads/writes retain their order: the delayed final copy crosses
only the independently proved private epilogue. No local, public parameter or
pointee type changes. The runtime fixture compares success/failure, null,
aliased earlier writes and all-bit patterns against the original operation;
scalar destinations, narrow words and floating returns are negative controls.

The helper is included and manifest-bound only in projections with an applied
terminal-output recipe. Historical projections do not acquire it merely from
new discovery. This representation step is not library ABI acceptance.

Current replay binds two calls (`006E3E49`, `006E5A06`) and resolves their two
output-depth argument diagnostics. Plain views retain **34 errors / 64
warnings**; the resumable-INT3 projection retains **12 errors / 64 warnings,
20/26 passing TUs**. Both per-address gates pass without changing the public
signatures, local declarations, original C or accepted Program. Five remaining
call-boundary and seven value-domain diagnostics are still explicit review debt.

### Original Q-063 candidate set

The 49 assembly/layout candidates comprise:

| Candidate | Applied | Review | Proof / refusal |
| --- | ---: | ---: | --- |
| Image-label use | 18 | 0 | Exact reference to initialized printable bytes plus bounded NUL; one `extern char[3]`, not a global definition |
| Local `_N_M_` piece | 4 | 0 | Exact stack root and subspan on every SSA input; bounded by the declared object |
| Missing gap-field view | 5 | 0 | Same root and PTRSUB offset, exact raw instruction memory width; no new member |
| Software breakpoint | 0 | 22 | Machine `INT3` has a continuation; synthetic High CALLIND/RETURN cannot safely be replaced by a source provider |

The image span at `007A4CCC` contains `%s` and is in writable image storage.
It is declared, not copied into a new initialized definition. Exact `&label`
uses become array decay to the same address. Pointer arithmetic and ambiguous
or unbounded image spans do not qualify.

Object views use `STLibraryRead<T, offset>(object)` or
`STLibraryView<T, offset>(object) = value`. The header uses bounded `memcpy` to
preserve unaligned object representation. These are storage views, not claims
about original members, element types, lifetime retyping or return ABI. The
existing physical declarations are unchanged. Read/write, signed-bit, untouched
neighbor and compile-time bounds fixtures exercise the helper independently.

`diagnostic_coverage.tsv` accounts for every baseline error. The separate
`boundary_review.tsv` accounts for all seven call-boundary and 12 value-domain
diagnostics in eight functions, with exact machine/token anchors, current
domains and recorded caller/callee coverage. Six rows require additional
machine coverage: 28 distinct recorded callers are outside the current
boundary inspection. Zero missing recorded callers still does not establish
complete def-use or close computed/address-taken frontiers. No row is enabled
for automatic ABI mutation.

The compiler gate requires unchanged signature/protection text, identical TU
coverage and nonincreasing errors at **each address**. A separate declaration-only
control is generated by the same sole writer into ignored `.st-local/`: it
replays only the proven image declaration/address decay, not the nine storage
views. This control exposes warnings previously suppressed by undeclared-label
errors. Its compiler diagnostics are retained in the debt report, not filtered.
The final view must introduce no new diagnostic message/family and increase
neither errors nor warnings relative to that control; the control itself cannot
introduce a new error relative to the raw baseline. This distinguishes newly
reachable diagnostics from a bad storage adapter without hiding either.
`verify-debt` replays the comparison. Raw C/ASM and the accepted application
manifest remain unchanged; no packed Program update is needed.

Actual Q-063 result: **7/26 TUs compile, 41 errors and 64 warnings**. The
unadapted baseline was 5/26, 68 errors and 46 warnings. The declaration-only
control has 50 errors and 64 warnings: all 18 additionally visible warnings are
the existing writable-string contract issue, exposed by fixing the image label.
The nine byte-storage adapters remove another nine errors without adding any
diagnostic to that control. The final error layers are 22 breakpoint, seven
call-boundary and 12 value-domain diagnostics. All 26 ABIs remain quarantined.
Validation includes 236 Python tests, 108 Java sources, native representation
checks, ILP32 compilation and an intentionally failing out-of-bounds fixture.
A complete repeat of analysis, both source projections and both compiler
checks produced byte-identical tracked references, source, proofs and reports.

## Q-064: separately verified resumable breakpoint projection

```sh
caffeinate -dims docker/run.sh library-breakpoints LIBRARY_OURLIB_SAPP
python3 tools/st_library_breakpoints.py verify-debt --scope recovery/ST.exe/libraries/OURLIB/SAPP
```

This command performs one read-only, no-analysis Ghidra session. It does not
edit a saved instruction, inject a Program override, change a type or open a
transaction. The wrapper also compares the complete project-file content hash
before and after the session. `STLibraryControlFlowView` overrides only the
decompiler callback for exact one-byte `CC`/`INT3` instructions. Each must have
the language's precise output-producing `swi(3)`/CALLIND/RETURN raw-p-code
contract, no user flow override, and the next decoded instruction in the same
function body. Every other instruction delegates to the original callback.

The temporary model is one opaque, output-free `STLibraryBreakpoint` userop
with a one-byte fallthrough. A fresh High CFG must retain the breakpoint and
have exactly one successor at that next machine instruction. The publisher
requires complete site/token coverage, unchanged Listing/High signatures and
protection, unchanged non-INT3 call/return anchors and direct targets, unchanged
bodies without breakpoints, and no new generic declaration/pointer tower at
any address. Ordinary SSA and structuring are rerun by Ghidra; source text is
not patched to delete a synthetic tail or manufacture a `goto`.

`config/library-breakpoint.hpp` executes a real resumable `int3`/`__debugbreak`.
It is not a no-op, an abort, or a noreturn assertion. The model assumes a
debugger/signal handler resumes without modifying the interrupted register
context; it does not claim application exception-handler equivalence. An
independent ILP32 native fixture exercises both the non-trapping branch and
actual SIGTRAP delivery/continuation with live input values.

Artifacts are intentionally separate:

- `breakpoint_view/` below the scope: bound fresh C, Clang tokens, High p-code,
  blocks, per-site proofs, recomputed storage adapters and frozen Q-063 baseline;
- `src/library-projections/OURLIB/SAPP/`: sole-generator-owned, quarantined
  26-TU projection, not added to the accepted application build;
- `breakpoint_debt/`: compiler diagnostics, members, nonregression gate and
  input/tool/file manifests.

Q-062 raw C/ASM and the Q-063 normalized reference remain available at their
original roots. Their storage recipes are not blindly replayed over different
local names or line positions: all 27 adapters are independently regenerated
from the projected markup and machine facts. The Q-063 compiler baseline is
frozen on the first publication and cannot ratchet forward. Projection errors,
warnings and diagnostic message/family counts must not increase at any address;
the verifier recomputes proofs and the gate.

Actual result: **22/22 sites in 19 functions proved; 18/26 TUs compile; 19 errors
and 64 warnings remain** (from Q-063's 7/26, 41 errors, 64 warnings). All 22
intrinsic errors disappear; the same seven call-boundary and 12 value-domain
errors remain. No member ABI is accepted. The accepted game, receipt and packed
Program hashes are unchanged.

The Q-066 neutral stack-storage rule additionally finds two oversized zero
footprints and three scalar locals sharing those same bytes. It retains the
raw C and signatures, but the generated reference/projection uses full 32-byte
carriers and exact contained stores. See
[`library-stack-storage.md`](library-stack-storage.md). These eight additional
storage edits do not establish a semantic message type or accept a library ABI.

## Q-065: boundary machine coverage and proof queue

`docker/run.sh library-boundary LIBRARY_OURLIB_SAPP` now inspects 323 functions,
212 beyond the original scope inspection, without broadening the 26-member
mutation/export selection. Exact SSA producers and forwarding wrappers exposed
the additional caller requirements missed by the earlier 28-caller estimate.
All 19 errors have proof/refusal rows; 15 relevant targets have 470 exact direct
callsites and no missing recorded callers. Runtime/computed frontiers stay open.

Two machine forwarding wrappers plus an all-path EAX constant proof expose one
additional hidden `void` return conflict. No ABI is applied or accepted, and
compiler counts remain 19 errors/64 warnings. See
[`library-boundary.md`](library-boundary.md) for replay contracts, artifact roots
and the next bounded shared-helper repair scope.
