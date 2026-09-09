# Machine output effects for scoped library boundaries

`docker/run.sh library-output-effects LIBRARY_OURLIB_SAPP` replays the verified
boundary inspection into `output_effect_audit/`. It opens no Program and changes
no type or prototype. The report is the callee/argument proof layer for Q-066,
not a completed shared-output repair or a library ABI acceptance receipt.

The implementation is split into neutral x86 memory effects, exact direct-call
argument transport, and the receipt-bound library adapter. Function names,
image addresses and existing semantic type names are not inference rules.

## Contracts

- A complete call-free CFG must start with an exact EBP frame. Unknown edges,
  missing branch targets, calls, x87 and unsupported implicit register effects
  produce a refusal. Only converged whole-register origins become evidence.
  Reentering the prologue or establishing a later EBP frame also refuses the
  analysis; a shifted frame must not recreate original incoming parameters.
- A store through an incoming parameter is recorded with its exact stack slot,
  width, instruction and source. Any preceding overlapping write to that
  incoming stack slot removes its entry-parameter identity.
- An exact value used as a memory base can prove its pointer role. Reloading
  the same address produces a separate value. A matching reload location is
  listed as a follow-up field-role witness, not silently equated across possible
  aliasing stores.
- Definite writes intersect over all reachable return paths. An optional
  output write cannot kill a caller's old lifetime on the paths which skip it.
- Transparent wrappers carry exact stack-argument identities and inherited
  store effects without claiming a semantic type or stronger write guarantee.
  Inspection follows the closed forwarding chain in both directions, including
  already inspected wrappers without compiler errors. Cycles cannot bootstrap
  an effect without an independently analyzed leaf.
  A direct wrapper requires an immediate `CALL` operand matching its exact
  reference. One recorded target of a computed call is not a direct-call proof.
  A callee-cleaned wrapper additionally requires the exact pushed-byte count
  to equal the unanimous immediate of every reachable callee `RET`. A
  caller-cleaned wrapper requires zero callee cleanup. Missing exits, mixed
  cleanup and double cleanup are refused independently of convention labels.
- Caller argument witnesses require exact right-to-left pushes and a bounded
  contiguous definition chain in a stable machine-proven EBP frame. Calls,
  branches, joins, partial definitions and implicit accumulator clobbers stop
  that proof. `LEA [EBP+offset]` identifies storage; a loaded stack word does not
  establish that it still holds its entry value.
- Each original compiler-error row remains present. Compiler complaints select
  inspection targets, but do not supply types. Full caller consumption, alias
  separation, post-call lifetimes, and protected transitions are separate
  obligations before any mutation can be proposed.

## Reports

`functions.tsv` records complete CFG analysis or the exact refusal;
`stores.tsv` records callee writes and their all-return guarantee;
`forwarding.tsv` records wrapper transport; `caller_arguments.tsv` identifies
the observed source of each relevant argument. `review.tsv` retains every
diagnostic and its remaining obligations. `caller_coverage.tsv` compares exact
inspected calls with the accepted recorded caller index, explicitly retaining
missing callers; this is not dynamic/address-taken closure. The manifest binds the accepted
boundary report and the transitive producer identity. Verification recomputes
the full output and rejects changed, missing or extra files.

`review.tsv` carries the boundary's explicit `origin` and `proof_id` through
the effect analysis. Compiler diagnostics and retained representation reviews
are counted from those fields, never from an ID prefix. Unknown origins,
missing representation proofs or a proof falsely attached to a compiler row
refuse the audit. An accepted declaration can remove a rendered adapter while
its historical boundary remains review; the current confirming result retains
six diagnostics and eleven representation obligations across eighteen targets,
with zero missing recorded callers.

This distinction matters for the current SAPP families: the node-insertion
helper initializes its incoming node's link on every return path, while the
lookup helper writes its optional output only on selected paths. A correct
return ABI and a correct output lifetime must be checked together.

## Exact address transport into a neutral argument word

`st_library_word_arguments.py` addresses a separate boundary from output
copy-back. A caller may already contain a proved neutral REP-STOS carrier,
while the callee retains a generic `undefined4` parameter. An exact local
`LEA` followed by a four-byte `PUSH` transports the carrier's **address bits**;
it does not pass the first buffer element and does not prove the public
pointee type.

The quarantined source may express that operation with
`STLibraryStackAddressWord<undefined4>(carrier)` only after replaying:

- the complete existing carrier-span proof;
- one direct CALL and every High operand's position in the current fixed
  signature, with a unique markup anchor for this bare carrier argument;
- the same unadjusted stack root in High and the physical LEA/PUSH slice;
- an independent callee dword read of that incoming slot, a stable frame and
  unanimous reachable RET cleanup matching all current stack slots.

An INT3 on those paths needs the existing exact resumable continuation proof;
it cannot be replaced with guessed fallthrough. Concrete or protected
parameters, variadic/custom layouts, adjusted addresses and a disagreement at
any anchor refuse the view. The helper copies the representation of the
pointer into a four-byte unsigned word; it performs no numeric conversion,
reads no buffer contents, changes no parameter or local type, and rejects a
64-bit pointer representation at compile time.

This is not parameter-domain or callback-ABI acceptance. Its exact
function/callsite/stack-slot remains a separate boundary-review root even if
the source now compiles. Historical compiler controls retain the full old
array-argument diagnostic; an exact replayed helper, unchanged raw call and
same machine anchors are required to explain its disappearance.

The accepted SAPP projection applies this rule at `006E5E3D`: the machine
carrier is 32 bytes, the incoming word is at stack offset 4, and the physical
callee read is `006E5CC4`. Its two normal RET sites agree on four-byte cleanup.
This removes one compiler diagnostic (12 → 11), not the parameter-domain
obligation. Eight representation-review roots and all eleven output call/escape
frontiers remain. All 638 contracts and the complete game/projection controls
pass; the Program and the raw library C are unchanged.

## Corresponding signed/unsigned scalar-cell views

`st_library_word_aliases.py` handles a narrower mismatch than a pointer/scalar
lifetime conflict: an existing four-byte `int` cell and its corresponding
unsigned representation. C++17 explicitly permits access through the
corresponding signed/unsigned type; this is not general type punning or
permission to perform array arithmetic through an unrelated pointer.
See [N4659, §6.10/8](https://www.open-std.org/JTC1/SC22/WG21/docs/papers/2017/n4659.pdf).

The quarantined projection requires an exact non-overlapping scalar member,
matching markup/High address and full-register machine address operation.
Every affected call must match its direct target and complete High operand
list. The independently inspected call-free callee must have a closed frame,
matching argument cleanup, and only offset-zero dword accesses to the input
cell. Adjusted roots, partial accesses, unknown calls and escaping words refuse
the proof. Loaded child values are distinct from the input-cell address.

A local may retain a corresponding-word address view only when its entire
rendered family is one exact member-address assignment and those proved call
operands. The original local declaration remains unchanged. No diagnostics,
function names, addresses or protected type labels establish the proof.

`STLibraryWordAlias<Word>` preserves the same address and rejects floating,
pointer, qualified, wider, same-sign and non-corresponding domains. Optimized
real ILP32 fixtures test alias identity, negative bit patterns, write-through
and null transport under strict aliasing. Each repaired assignment/call remains
an address-stable review obligation. The frozen compiler control accepts only
the exact disappearing signedness diagnostic, unchanged raw line and anchors,
and unique replayed helper in the generated context; no blanket cast allowance
or compiler-baseline replacement is introduced.

The accepted SAPP checkpoint has three such views in `006E3DD0`: the member
address at `006E3EBF`, its insertion call at `006E3EC6` and the separate removal
call at `006E3FC1`. The resumable projection moves from 11 to 8 errors, retaining
64 warnings and 20/26 passing TUs. Plain views move from 34 to 31 errors; raw C,
Program types and the packed snapshot remain unchanged. All three exact old
diagnostics survive in `compiler_control_word_alias_transitions`; their sites
remain review roots rather than silently accepted pointer/ABI contracts.

## Return-role proof boundary

The separate `return_roles.tsv` / `return_paths.tsv` layer examines complete
GPR-only return CFGs, with exact register-copy equivalence killed by each new
definition. Same-address reloads and loop iterations cannot preserve a dead
value identity. Memory operands prove the role of their base, not an arithmetic
destination defined by that instruction. Witnesses distinguish `def@`, `use@`
and `call@` anchors.

A direct self-call may contribute an unchanged full-EAX induction term only
with exact stack-argument and all-return cleanup evidence. Every finite
return must end in an independently dereferenced word, zero, or another such
self-call result; an unrooted recursive cycle cannot manufacture a pointer
proof. x87, non-self calls, unknown/scalar exit values and unresolved control
flow are explicit refusals. No callee-saved register is implicitly trusted
across recursion. `forwarded_return_roles.tsv` then carries a proved root
through exact transparent wrappers.

These are register roles at machine returns, not proof that a source function
must return a value: an otherwise valid `void` function may leave incidental
bits in EAX. Caller consumption, exact pointee identity, incoming ABI and local
lifetimes still need separate proof before a prototype can change. This layer
does not add automatic pointer-return proposals to `library-return-trial`.

### Fixed-word output cells and guarded writes

`word_outputs.tsv` separately proves a complete four-byte write-only parameter
lifetime. It replays an independent unescaped callee-frame contract before
retaining an incoming-slot identity across unrelated heap writes. Explicit
incoming-slot writes, frame escapes, pointer transfers, adjusted/partial
accesses and output reads refuse this narrower contract. The ordinary parameter
domain analyzer keeps its original conservative mode; the frame rule is opt-in.
Explicit two-/three-operand full-register IMUL is modeled, but one-operand,
partial and pointer-domain multiplies remain refusals.

`nonnull_write_returns` is an additional conditional obligation, not an
unconditional must-write claim. The path-sensitive proof constrains only exact
null tests of this incoming output pointer and records the exact full-EAX bits
at every return. A return value qualifies only when every matching path writes
the complete cell; an unknown unwritten return cancels it. The present lookup
leaf writes either output on return bits `0x00000000` when that output argument
is non-null. Its two `0xfffffffc` return paths retain the old caller value.
This proves neither signedness nor an output pointee, and a caller must still
prove its non-null storage, return guard and post-call lifetime before using it.

`forwarded_word_outputs.tsv` carries that extent/guard only through exact
one-to-one argument wrappers with proved cleanup. Reusing one incoming pointer
in several outgoing slots refuses the transfer. `word_output_arguments.tsv`
retains every relevant caller witness. A new optional argument witness crosses
an EBP/ESP write only after independently recomputing entry-relative stack
coordinates and proving no overlap with the requested outgoing word. It refuses
partial overlaps, arbitrary memory bases and unknown/dynamic stack coordinates;
no calling-convention label supplies a missing stack delta.

The accepted snapshot has two proved root cells, six forwarded cells and 18
caller witnesses: eight stack addresses, six wrapper stack-word transports,
two nulls and two unresolved origins. In particular, a local initialization
after PUSH in `006E56B0` no longer incorrectly blocks its two disjoint argument
witnesses. These facts do **not** resolve the 14 SAPP compiler errors: the second
heap reload still carries `opaque_word`, not a fabricated pointer type. The
next obligation is complete guarded caller consumption and lifetime/alias
separation for each output, retaining equality-only or escaped consumers as
review. Do not replace the existing known-width parameter with `void *` merely
to make different pointer depths compile.

All 607 public/container tests and Java neutral contracts pass. Publication
and independent whole-report replay pass; the prior effect, caller and return
tables are byte-identical. The game source cache independently verifies the
same receipt/producer/inputs and all 339 files, so no source generation,
Program/snapshot mutation or redundant whole-game compilation is claimed.

### Guarded reloads and terminal output ordering

`output_consumers.tsv` and its reload/access/flow/frontier tables retain eight
exact stack-output contexts. Six yield seven path-local, full-word reloads
after the independently proved zero-status guard. Four reloads are used as
memory bases; none supplies a semantic pointee. Eleven frontiers remain:
four calls before a reload, five later call boundaries and two storage escapes.
These witnesses do not prove dominance against foreign incoming paths or
whole-local lifetime separation. Full-word memory equality is recorded as
equality, not scalar use or pointer-type evidence.

`terminal_outputs.tsv` independently proves a stricter ordering prerequisite:
the selected output address has only null tests, exactly one four-byte store,
an exact zero-return write discriminator and only a private frame epilogue
after that store. The object-word output qualifies; the index output does not,
because further memory reads follow its store. Four exact one-to-one wrappers
carry the qualifying terminal contract. Delaying the latter write across
observable work is explicitly refused. This is not yet a source adapter or
permission to erase the existing `undefined4 *` boundary.

The next bounded implementation is a representation-preserving terminal-output
adapter: a private word passed to the real callee once, followed by an exact
four-byte copy back only on its proved success discriminator. It additionally
requires exact machine/High/markup caller binding and executable alias/order,
failure and null controls. No public type is inferred from compiler errors.

`return_consumers.tsv` slices each exact direct call result through full GPR
copies. `return_accesses.tsv` records first-level byte offsets/widths;
`return_flows.tsv` records exact outgoing PUSH slots and unchanged return
forwarding. `return_frontiers.tsv` keeps calls, spills, adjusted/narrow uses,
unsupported instructions and unresolved control flow explicit. The slice stops
only when every exact register copy is dead, returned or proven zero by an
adjacent full-word test. Paths remain separate at joins; a same-location reload
is not an alias. No convention label silently preserves a register across a
call. An unrelated unresolved caller block after the value is dead does not
invalidate that local slice. This is not a memory-safety or termination proof.

`return_coverage.tsv` separately compares the recorded callers with inspected
machine sites and retains non-call incoming references. A closed register slice
is not a closed interprocedural ABI: outgoing argument roles, pointee identity,
saved-register preservation and escaped memory still need their own proofs.

`consumer_parameters.tsv` now follows exact outgoing returned-word PUSHes to
the callee's entry-dominating incoming-stack load. The prefix must establish
the ordinary EBP frame and contain no branch, call, join, unknown write, partial
definition, frame reset or ambiguous memory read before that load. A new read
of the same slot does not extend the first value's identity. The shared exact
register engine then records independent callee accesses and every remaining
call/escape frontier in `consumer_parameter_accesses.tsv` and
`consumer_parameter_frontiers.tsv`. `consumer_parameter_edges.tsv` binds the
producer call, outgoing push/call, incoming storage and callee load together.
`consumer_parameter_coverage.tsv` separately retains all recorded callers and
non-call references; the three inspected pointer-result edges do not license
retyping every incoming value of that callee.

## Independent frame-preservation obligation

`frame_contracts.tsv` and `call_frame_boundaries.tsv` now separate register and
stack preservation from the existing argument/domain frontier. The machine
rule tracks exact saved words, full/partial stack writes, ESP/EBP offsets and
restores across the complete normal-return CFG. It requires an exact entry
frame and balanced stack plus original EBX/ESI/EDI/EBP on every RET. Escaping
private frame addresses, unknown memory widths, incoming/return-address writes,
stack mismatches, unsupported effects and indirect/unproved calls refuse it.

A self-call may use only the simultaneous saved-frame induction hypothesis;
there must also be a non-recursive CFG return path. Other calls require an
independently proved callee from the same fresh machine snapshot. Bottom-up
composition cannot bootstrap mutually recursive unknown contracts. This proves
preservation on finite normal returns, not termination, memory safety, source
return type, or a semantic pointee. Conservative `entry_reads` includes saved
register pushes and possible implicit call inputs; it is not a parameter list.
Partial register writes cannot hide the prior upper bits as a full-word kill.

The current scope proves the recursive root `006E4540`, its wrapper `006E45A0`
and child walker `006E45C0`. Their exact stack cleanup is 8, 4 and 4 bytes.
Three of the seven existing call frontiers now have an independent frame proof;
the other four retain computed-call, exception/CFG or private-frame-use refusals.
All seven original domain/effect frontiers remain present. No pointer return,
caller lifetime, Program declaration or compiler error is declared repaired
merely because its frame-preservation sub-obligation has been proved.
Publication and independent full-report replay pass. All 572 public/container
tests and Java contracts pass, including recursive-bootstrap, cleanup, partial
saved-word overwrite, frame-escape and returned partial-register controls.
The accepted 339-file game source is unchanged and passes its exact reuse gate.

`entry_register_contracts.tsv` adds a separate no-use-before-definition proof,
not an interpretation of the conservative `entry_reads` column. Starting at
the actual function entry, every incoming register path is followed through
independent full definitions and independently checked callee kills to a return.
A matching POP revives the saved incoming value, so a later semantic read
cannot hide behind an earlier full definition. Partial reads/writes and untouched EAX returns
refuse it. Saved incoming words may only be consumed by their matching POP:
even a contained byte/word load, a rewrite, or use as an outgoing argument
rejects the frame prerequisite. This prevents a saved-register slot from hiding
a custom input ABI. Unknown/mutually recursive no-use contracts do not
bootstrap themselves.

The current three frame-proved functions provide 12 such register witnesses:
EAX/EBX/ESI/EDI for each. The same three call-boundary rows record these facts
in `no_implicit_inputs`; the four other boundaries remain unproved. The next
composition step must combine preservation, no-implicit-input and exact
forwarded stack-argument domains before continuing a returned-pointer slice.
Neither witness by itself clears the seven original argument/effect frontiers.
Full report replay, all 578 public/container tests and Java contracts pass;
the game remains at its exact accepted 339-file payload.

## Current verified result

The composed consumer layer retains the standalone controls and emits
`composed_parameters.tsv`, `composed_return_consumers.tsv`,
`composed_return_frontiers.tsv` and `composed_call_crossings.tsv`. A crossing
requires independent exact frame cleanup/preservation, absence of hidden
incoming-register consumption and a whole incoming-stack value domain for
each forwarded root. Saved registers are not trusted from a convention label.
The engine cannot invent an alias or a continuation; no caller/return type is
changed. A callee parameter may close through a cyclic finite state graph
only with independent dereferences, no scalar/escape/return-forwarding uses,
no additional incoming-slot reads and no unproved call edges. This establishes
a value-domain invariant, never termination or an original semantic record.

The bounded replay proves the child-walker's `stack:4` address domain and
crosses its recursive edge. Two lookup-result caller slices close across that
argument boundary. Continuing a third slice past its second lookup and child
walk reveals three later boundaries instead of hiding them. Standalone counts
remain six closed/six review; the composed result is eight closed/four review,
with six remaining call frontiers. Six exact crossings include the callee
parameter slice and an independently killed unused volatile input. No Program mutation, return promotion or compiler-error
reduction follows merely from these proofs.

`volatile_entry_kills.tsv` is the narrow complementary rule for a returned word
which was not passed, copied to preserved state or stored. Every remaining
volatile copy must be completely overwritten before any read/save/call in the
exact callee entry prefix. This ends only that value's lifetime; it does not
prove callee cleanup, return behavior or exception semantics. Partial reads,
saves, branches, unknown effects and any forwarded root refuse the rule. The
current instance ends unused incoming EAX at `006A5E43`; later exception paths
cannot consume bits which the entry never transported. It is not an ABI
acceptance of the exception helper.

Publication and complete independent replay pass, together with all 588
public/container tests and Java contracts. A fresh whole-game source generation
matches the accepted 339-file inventory and source manifest exactly. The
shared slice extension is opt-in; its current producer closure is outside the
game writer, so no source/receipt/epoch hash is manually rebound.
Fresh compilation matches the retained warning-inclusive unlimited-error
control: 328/328 passing TUs, zero errors, 1,477 existing warnings and complete
per-address diagnostic nonincrease. A mismatched default-baseline invocation
was refused; no baseline/configuration was rewritten to accept it.

After the exact pointer-word representation pass, the current diagnostic-rooted
boundary has 143 functions and 14 errors. The effect audit has 15 targets
(three complete leaf results, 12 refusals), the same five store effects and
86 caller-argument witnesses. All seven effect-bearing entries have recorded
caller coverage. The pointer-return root/wrapper, six closed and six open
consumer slices, and seven call-boundary frontiers below are unchanged. This
smaller discovery scope does not discharge the separate owner-layout or
producer-ABI obligations retained with the five new storage proofs.

The following counts describe the preceding 19-error checkpoint:

The 18 boundary targets yield three complete leaf CFGs and 15 explicit
refusals. Five stores distinguish one same-value pointer word, one zero word,
and three opaque words. Eight wrapper effects and 86 caller-argument rows retain
nine exact stack addresses, nine stack values, six constants, two nulls and
60 unresolved slices. All 19 compiler-error rows stay in the review queue;
none is silently declared repaired.

All seven effect-bearing entries now have their recorded direct callers
inspected. The confirming boundary plan contains 324 functions and includes
the previously missing caller `00581BF0`. There are zero missing recorded
callers; independent output-type and lifetime obligations remain open.

The return-role replay proves one root (`006E4540`) and one transparent wrapper
(`006E45A0`). The root has a closed `pointer|zero|recursive` EAX domain and
`RET 8`; its wrapper pushes eight bytes and returns with `RET 4`. No source
basename, current `int` return or anonymous record name supplies that evidence.
These generated examples are not embedded address rules. The two corresponding
assignment diagnostics remain review-only until the concrete consumer/storage
and protected-transition obligations close.

The consumer layer covers 12 sites: two calls of the recursive root and ten
calls of its wrapper across nine callers. Six register slices close; six retain
seven call-boundary frontiers. Twelve direct accesses cover dword offsets 0,
4 and 8; five flow rows record exact forwarding. There are no observed narrow
or arithmetic consumers in these bounded slices, but that does not discharge
the remaining frontiers or prove a complete 12-byte record type.

The next bounded consumer work is not another whole-corpus scan. The seven
current frontiers split into two calls of the recursive child walker, two calls
of the recursive dispatch helper, one second lookup, one computed slot-`0x20`
call and one exception-reporting call. The exact incoming word is loaded from
`[EBP+8]` and used as a memory base in both child/dispatch helpers; the former
reads `+8`, while the latter reads `+0/+4/+8`. That establishes inspection
targets and byte roles, not a common nominal record. Prove saved-register
restoration, outgoing argument effects and receiver/callback obligations
before continuing those slices or changing a return prototype. In particular,
the computed-call and exception paths cannot borrow preservation merely from
a convention label or a matching record layout.

The incoming-consumer layer binds three exact outgoing calls to two callee
entry words. Six independent dword accesses prove that these first loaded
values are used as addresses. Both retain call/recursive frontiers; this is not
yet a complete entry ABI, pointee, or register-preservation proof. No signature,
source payload or remaining compiler diagnostic changes at this checkpoint.

The public tooling suite has 405 tests, including synthetic positive/negative
CFG, alias/reload, partial-register, argument-width and publication cases.
Publication seals its inputs and completed staging output before the atomic
move; repeated publication is byte-identical and a modified report is rejected.
