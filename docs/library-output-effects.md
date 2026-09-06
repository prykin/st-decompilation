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

This distinction matters for the current SAPP families: the node-insertion
helper initializes its incoming node's link on every return path, while the
lookup helper writes its optional output only on selected paths. A correct
return ABI and a correct output lifetime must be checked together.

## Current verified result

The 17 boundary targets yield three complete leaf CFGs and 14 explicit
refusals. Five stores distinguish one same-value pointer word, one zero word,
and three opaque words. Eight wrapper effects and 86 caller-argument rows retain
nine exact stack addresses, nine stack values, six constants, two nulls and
60 unresolved slices. All 19 compiler-error rows stay in the review queue;
none is silently declared repaired.

All seven effect-bearing entries now have their recorded direct callers
inspected. The confirming boundary plan contains 324 functions and includes
the previously missing caller `00581BF0`. There are zero missing recorded
callers; independent output-type and lifetime obligations remain open.

The public tooling suite has 348 tests, including synthetic positive/negative
CFG, alias/reload, partial-register, argument-width and publication cases.
Publication seals its inputs and completed staging output before the atomic
move; repeated publication is byte-identical and a modified report is rejected.
