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

## Next bounded stage: resumable breakpoint control flow

Q-064 should recover the machine continuation of the 22 INT3 sites in 19 SAPP
functions. Ghidra currently models these as `swi(3)`, a synthetic indirect call
and a synthetic return. Declaring `swi`, inserting zero values or using
`abort()` would hide a real control-flow error. Reconstruct the continuation
only with complete machine/SSA agreement, or explore a separately fingerprinted
temporary decompiler view without changing the authoritative Program. Prove
that resumed paths preserve setup instructions, values, labels and return paths.
Retain the raw reference, scoped selection, warning visibility and nonregression
gates. Broader library ABI repair follows only after this CFG obstacle is
removed and the explicit caller-coverage gaps are filled. No mass body import,
COFF provider, CRT replacement or linking belongs to this stage.
