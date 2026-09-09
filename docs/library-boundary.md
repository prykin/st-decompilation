# Scoped library boundary evidence

Q-065 closes the **inspection** gaps behind the SAPP compiler diagnostics. It
does not close their ABI/type obligations, modify Ghidra, or expand the selected
26-member library export. Q-057–Q-059 and the accepted 328-TU game stay closed.

```sh
caffeinate -dims docker/run.sh library-boundary LIBRARY_OURLIB_SAPP
python3 tools/st_library_boundary.py verify --scope recovery/ST.exe/libraries/OURLIB/SAPP
```

The first command requires the accepted linker/scope inventory and verified
Q-064 breakpoint projection. It derives a diagnostic-rooted inspection plan,
opens Ghidra with `-noanalysis -readOnly`, and compares the full project-file
content hash before and after. The existing `STLibraryEvidenceAnalyzer` reads
instructions, raw p-code, references, Listing storage and protection. It does
not decompile these additional callers or run recovery appliers.

Verified `terminal_word_output` and `pointer_word_store` recipes remain separate
inspection roots even when their compiler errors disappear. The breakpoint
projection must first pass its complete independent replay; the retained root
then rechecks the exact machine/markup anchor, four-byte width and direct call
target where applicable. Its identity uses function, anchor and recipe kind,
not a source line, variable spelling or diagnostic message. Duplicate or missing
anchors are hard failures. These rows carry `origin=source_representation` and
the recipe ID; they are review obligations, not fabricated compiler errors or
accepted pointee types. The same bounded producer/wrapper/caller expansion
applies, without expanding library export or mutation membership. Both the
diagnostic and representation manifests bind every discovery iteration.

An accepted parameter change can make the *adapter itself* disappear. That
does not discharge the public pointee, recursive-node or return obligations
which the representation had deliberately left open. The audit therefore
also reads the validated declaration epoch's immutable corresponding-word
history. Missing active recipes retain `epoch-view:` review roots with their
original proof IDs and fresh exact machine call/assignment anchors. The same
caller/forwarding expansion still runs. Missing instructions, changed direct
calls, duplicate history or conflicting active proof IDs refuse publication.
Erased or ambiguous markup keeps an explicit machine-only frontier; it cannot
borrow a neighboring line or invent a High lifetime. The epoch digest binds
every iteration, and `retained_epoch_obligations` counts this subset of the
ordinary representation obligations. No historical recipe is reapplied to C++
and no baseline/accepted capsule is rewritten.

The post-parameter confirming result has six compiler-error rows plus eleven
representation obligations, including three retained epoch roots. Inspection
again covers 324 functions / 119,615 instructions, 18 relevant targets and
474 exact direct callsites, with zero missing recorded callers. The temporary
298-function / eight-obligation replay was incomplete review retention and is
not the accepted boundary. No new Program mutation accompanies this repair.

## Historical first inspection

This table records the initial Q-065 checkpoint; the current confirming
Q-066 result appears below. The source-hidden return described here has since
been repaired through the accepted return-only transition.

| Measurement | Result |
| --- | ---: |
| Selected library bodies | 26, unchanged |
| Inspected functions | 323 |
| Additional recorded callers beyond Q-061's 111 inspected functions | 212 |
| Inspected instructions | 119,218 |
| Diagnostic owners | 8 |
| Explicit compiler-error rows | 19 |
| Relevant producer/callee/owner targets | 15 |
| Exact direct callsites into those targets | 470 |
| Missing recorded callers | 0 |
| Exact incoming-frame operand facts, not inferred types | 51 |
| Exact transparent wrappers / constant-return callees | 2 / 1 |
| Additional machine-proven, source-hidden return conflict | 1 |
| Automatic mutations / accepted library ABIs | 0 / 0 |

The earlier estimate of 28 missing callers considered nearby diagnostic call
boundaries only. Following the diagnostic value's exact High SSA definition
also reaches `DArrayCreate`: its 186 recorded callers included 182 outside the
old inspection. Following exact machine forwarding wrappers adds the remaining
shared-helper callers. The union is 212, not an arbitrary radius or a broad
call-graph ownership expansion.

The separate Q-064 source still has **18/26 compiling TUs, 19 errors and 64
warnings**. This audit changes neither source nor that compiler result.

## Evidence contracts

- A producer traversal crosses only same-width `COPY`, `CAST` and
  `MULTIEQUAL`; it retains all reaching producers. Loads, arithmetic, partial
  widths, unresolved definitions and the bounded traversal limit remain named
  frontiers. Reaching a call selects inspection, not trust in its return type.
- An exact direct call requires one machine `CALL` target. A computed-call
  reference is not promoted to a direct edge. Recorded callers, observed
  direct sites and other incoming reference kinds remain separate columns.
- CFG closure uses only Q-064's independently proved INT3 continuations.
  Computed jumps remain open at `006E3E37` and `006E59D5`; inspecting every
  recorded caller cannot prove every runtime target or return path.
- An `EBP + offset` operand records its exact width and read/write/address role,
  with `entry_type_proved=0`. Frame origin, pre-write input lifetime, escapes
  and callee output effects still require independent proof.
- A transparent wrapper has one contiguous exact frame/push/call/cleanup/return
  sequence. Argument order and one unadjusted receiver-member load are recorded.
  No post-call EAX or x87 modification is allowed. Forwarding alone does not
  decide whether EAX, x87 or neither is the source return.
- Constant-return analysis requires a closed, call-free and x87-free reachable
  CFG. Every return must define a complete EAX constant. Unknown/partial writes,
  unsupported implicit definitions and missing paths fail closed. This proves
  a machine word, not signedness, an enum, a pointer or a semantic class.

`006E3A70` illustrates why compiler errors alone are insufficient. Its source
then said `void`; the machine wrapper forwards `006E3450`'s unchanged EAX.
The callee's three reachable returns produce exactly `0` or `0xFFFFFFFC`, with
no calls or x87 operations. The wrapper's recorded caller immediately executes
`TEST EAX,EAX` at `006E3E4E`. A coupled output-buffer and return correction is
needed: fixing only the currently reported pointer-depth argument error would
expose the hidden void-value error. `006E5360` forwards the same helper but
already renders a non-void return. These addresses are generated examples, not
rules embedded in the analyzer.

## Reports and replay

Everything is under
`recovery/ST.exe/libraries/OURLIB/SAPP/boundary_audit/`:

| Artifact | Meaning |
| --- | --- |
| `plan/` | Exact selection, additional inspection, diagnostic/producer/caller reasons and input bindings |
| `machine/` | Read-only Program facts for the complete current inspection |
| `coverage.tsv`, `callsite_coverage.tsv` | Recorded callers versus exact direct sites, other references and open CFG/runtime coverage |
| `parameter_accesses.tsv`, `machine_facts.tsv` | Exact operand facts and conservative reachable-CFG summary |
| `review_queue.tsv` | All 19 errors with machine/p-code anchors, observed storage/domains, protection and explicit proof obligations |
| `wrapper_forwarding.tsv`, `constant_returns.tsv`, `return_review.tsv` | Replayable machine chains and the additional hidden return conflict |
| `summary.json`, `manifest.json` | Counts, audit-only status and all input/tool/file hashes |

Verification derives the plan again and replays every evidence table, CFG fact
and summary. It rejects changed input receipts, source-debt bindings, machine
facts, tool hashes or unexplained output. No workstation path or run timestamp
is introduced. Fresh read-only inspection and publication replay are deterministic.

The 19 error rows split into five owner-field pointer-role, four output-buffer
indirection, three local-domain, two call-boundary, two callable-member, two
heterogeneous-payload and one array-argument obligations. Every row is review
only; current nominal types and `USER_DEFINED` are never independent evidence.

## Next bounded work

Boundary planning is a read-only fixed point, not a single inspection. After
each machine export, the next plan also examines the newly inspected exact
forwarding wrappers, including siblings without their own compiler diagnostic.
Their recorded callers become inspection requirements. All plan payloads must
be byte-identical on a confirming iteration before publication; the verifier
independently reconstructs that final plan from the final machine snapshot.
Eight nonconvergent passes fail without publishing a partial audit. Each pass
checks that the project files are unchanged. Neither reverse wrapper discovery
nor caller coverage expands the selected library body/mutation scope.

The current post-return replay inspected 324 functions (119,615 instructions),
18 relevant targets, five exact wrappers and 474 direct callsites. Both the
boundary and output-effect audits now have zero missing recorded callers.
The two-pass machine inspection and confirming unchanged plan resolve the
missing sibling-wrapper caller; the library remains 18/26 TUs with 19 errors
and 64 warnings. The accepted game has 328/328 error-free TUs and the same
1,477 existing warnings in the explicit warning-inclusive comparison.

The callee-cleaned wrapper rule recovers the previously omitted
`006E45A0 -> 006E4540` edge without growing the 26-member source selection.
It requires exact pushed bytes and a closed unanimous `RET n` proof from the
callee. Caller-side `ADD ESP` additionally requires zero callee cleanup, so
the two mechanisms cannot silently double-clean the stack. The independent
recursive return-role audit is in `library-output-effects.md`; it proves a
pointer role, not a nominal return type or permission to mutate a game wrapper.

Q-066 should prove the shared output-buffer/forwarded-return chains first,
followed by linked-node helper domains and consumer-local payload lifetimes. The
required shared helpers extend beyond the 26 selected library functions and
include accepted game boundaries. Their mutation needs an explicit scope
promotion and a new accepted Program/export/source/snapshot cycle; this
read-only inspection plan does not authorize it. Protected declarations remain
separately reviewed, not silently overwritten.

Physical callback-slot ABI and context-dependent virtual forwarding are a
separate obligation; a slot currently typed `void *` is not permission to cast
it into a callable. There is no mass library recovery, provider stub, CRT
replacement or link target in Q-065.

### Next owner-field proof, after the coupled private-boundary controls

The five owner-field diagnostics share one exact producer, `006AE290`, and
stores into `AppClassTy` at offsets `0x0C`, `0x10`, `0x14`, `0x28`, and `0x2C`.
The installed members are four-byte `undefined4` storage. Their current
`DArrayTy *` producer signature is a discovery lead, not independent permission
to publish that nominal member type.

The producer's machine body distinguishes caller-provided storage from a
32-byte allocation, clears eight words on the former path, sets exact words
at `+8` and `+0x14`, and returns through `RET 0x10`. Its failure path passes the
address of the reused incoming slot to `006AB060`; success also calls
`006AE230`. A complete return proof must cover these call effects and the
allocator, not assume that the incoming slot retains its pre-call value.
The resize helper's existing source shows runtime stride/capacity arithmetic
and a callback, so geometry alone cannot establish a complete public layout.

Next inspect those exact producer/helper machine bodies, every store and use
of the five owner members, and the generated-member protection baselines.
Prove a neutral pointer role first; a concrete DArray view needs its separate
complete producer/layout contract. Retain the existing names and unrelated
class components. These observations are review-only and have not changed
the Program or reduced the 19-error library baseline.

A separate representation-only route now passes its scoped compiler gates:
retain each neutral member and reproduce only its exact four-byte pointer store with
`STLibraryStoreWord`. This does not discharge the producer/layout proof above.
Its eligibility is derived from High/markup and the exact CALL-to-MOV register
slice, not from `DArrayCreate`, `AppClassTy`, or these example addresses.
Five stores remove five errors; the separate SAPP breakpoint projection has
20/26 passing TUs, 14 errors and the same 64 warnings. No Program mutation or
library ABI acceptance follows from this representation result.

Rebuilding the diagnostic-rooted boundary now inspects 143 functions and
37,060 instructions, with 107 exact sites into 15 relevant targets and no
missing recorded callers. The drop from 324 inspected functions is the exact
consequence of removing five diagnostics, not deletion of Program bodies.
The frozen `source_views/boundary_review.tsv` still retains the original 19
obligations, including the five unresolved owner/producer type obligations.
The current 14-row compiler queue and that retained semantic debt serve
different purposes; neither is a license to skip future caller coverage.

### Bounded callable follow-up

The two remaining callable diagnostics in `006E4FC0` come from physical slot
`+8`, currently emitted as `void *`, not from `DoneApp` or the sleep slot.
The recorded tables at `0079B0A8` and `0079E16C` install `00402B44`, an exact
direct thunk to `0056A820`. That five-byte body is `MOV EAX,[ECX]` followed by
`JMP [EAX+4]`: it forwards dynamically to the same receiver's slot `+4`.
It is not a fixed call to one semantic method and its generic Listing signature
does not independently prove an ABI.

The next useful general rule is exact virtual-tail forwarding, composed with
the complete independently proved physical slot family. Inspect fresh machine
facts for the bridge, both physical target families, caller result consumption
and cleanup before proposing a slot type. Do not copy a weak neighbor signature,
invent a `void` return from this single discarded result, or replace the bridge
with a named direct call. The new [physical virtual-tail audit](library-virtual-tails.md)
independently captures the bridge, 14 actual table words and both destination/alias
chains. It inspects 123 functions without expanding the selected library bodies.
Raw BRANCH p-code confirms a JMP alias despite its Listing CALL_RETURN override.
The remaining INT3/return and runtime receiver-table obligations still refuse
an ABI proposal; no callable mutation is authorized by this inspection.

The next machine-effect layer is documented in
[library-output-effects.md](library-output-effects.md). Its exact writes and
caller argument witnesses remain distinct from mutation proposals and full
post-call lifetime proof.
## Nullable forwarding wrappers (review only)

`library-trial-frontier` now retains a separate `word-forwarders/` audit after
verifying the complete machine capture. Its general machine contract is one
full incoming stack word, an exact null branch, an unchanged pushed word,
an exact thunk chain, and complete matching caller/callee stack cleanup.
Partial or adjusted arguments, competing/missing edges, cyclic thunks and
double cleanup refuse the proof. It never infers a return or semantic pointee.

The historical accepted-state capture identifies `006A5E90`: its propagated
`short *` has no direct pointee access in this wrapper. There are 140 recorded
and inspected direct callsites; the conservative argument tracker leaves 119
values unresolved and identifies 21 incoming-stack transports. This is not
enough to invent a replacement public type. The fresh audit records the exact
machine witness, every caller-transport refusal and the remaining downstream
domain obligation, with `apply=0`. Neither the name of a heap routine nor its
current nominal pointer is an independent proof.
