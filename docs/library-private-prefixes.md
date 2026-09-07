# Function-private recursive-prefix probes

This Q-066 layer repairs a private data view, not a public class or library ABI.
It is separate from the accepted game and from the broad recovery analyzers.

```sh
caffeinate -dims docker/run.sh library-private-prefix-trial \
  LIBRARY_OURLIB_SAPP .st-local/library-parameter-trial.CONTROL \
  .st-local/library-private-source-trial.REJECTED
```

Both controls must be complete and sealed. The failed full-source control must
contain `full-source/rejected-high/`: exact High SSA captured while the rejected
candidate was still live, before its enclosing transaction rolled back. Older
failed controls without this capture are discovery input only. Do not relabel
their failed export receipts or generate accepted source from them.

## Independent proof

`st_library_private_prefixes.py` admits one function-local recursive family:

- One exact four-byte image-word load supplies the independent root. A High
  copy moved to a branch needs the physical adjacent `MOV / TEST / JZ-or-JNZ`
  witness; a RAM `INDIRECT` effect is not a preserved private value.
- Every backward origin is that root, a same-word copy/cast/unanimous PHI,
  null, or an exact offset-zero four-byte recursive load. Unknown parameters,
  scalar/call-produced roots and unrelated cycles are refused.
- Every pointer use is checked. Constant High offsets must agree with the one
  raw memory operand and its width. Unknown indexing, partial transports,
  overlapping fields, scalar/return/indirect-call escapes and a competing
  first-word view refuse the family.
- Two non-link fields currently require complete signed dword-comparison
  consumption. The signed Jcc must follow the exact flags definition, and an
  all-predecessor machine def-use check must connect its register to the field
  load. A nominal `int`, an unrelated GPR or a current pointer scale is not proof.
- Direct calls remain explicit existing word-transport boundaries. They do not
  prove a semantic callee parameter or return, and the probe changes neither.

The resulting record contains one self-pointer and the independently accessed
signed words. Gaps remain unknown. Its size is the observed prefix extent, not
an allocation size, array stride, complete runtime object or recovered original
class. Identity is derived from the containing function and exact link-load
anchor. Two functions do not merge their records just because they read the
same mutable global or have matching geometry.

### Neutral image-rooted transport spans

`st_library_private_transports.py` covers a distinct private view. The diagnostic
queue contains only addresses whose sealed candidate gained raw offsets or
undefined uses. The diagnostics do not prove a type: each candidate separately
requires one exact readable, non-executable image-word load, a complete local
COPY/CAST family, and at least three independent constant-offset dword accesses.
Every High offset and access width must match the machine memory operand.
Partial/overlapping accesses, indexed arithmetic, competing origins, PHIs,
scalar/return/indirect escapes and stores of the private root refuse the family.
Exact existing direct calls remain explicit word-transport boundaries; they
license no change to the callee's public parameter or return.

All recovered members are neutral `undefined4` transport words. No signedness,
pointer pointee, original member name or complete allocation extent is claimed.
These records use `PrivateTransport_FUNCTION_LOAD`, remain function-private and
cannot merge with recursive-prefix records or another same-shaped global view.
Multiple independent candidate families in one function currently refuse
attachment rather than selecting a winner by iteration order.

For an initial image COPY hoisted by High to the function entry, the machine
witness may cross only a bounded straight-line register-preserving prologue:
register pushes, NOP, and moves into other registers which do not use the root.
Calls, branches, memory stores, root uses and unmodelled effects refuse it.
The Java probe must independently find the unique normalized initial image COPY
and a replayable dynamic hash at that entry or exact physical load. When
normalization erases that COPY, the full High graph must still contain its
exact initial image origin and an existing unprotected register HighSymbol
whose storage matches the physical MOV destination and whose PC is that load
or the independently proved entry. Ghidra's normal HighSymbol update may then
attach the complete private view. A synthetic HighSymbol instead needs its
standard `DynamicEntry` to replay to the exact initial image word; a late hash
which supplies only a name cannot prove early type attachment.

When both mappings disappear, the alternative probe requires a separate
closed machine-register lifetime. The physical image load is its only
definition; every reachable instruction and branch is covered until register
restoration and return. Partial writes, reuse, missing/computed edges,
live/restored joins and opaque effects refuse it. Every call must resolve in
High to an existing non-custom, non-injected calling convention which explicitly
preserves the complete register. The full High origin/use proof is still
required independently. Only a new local at that exact load may be tested;
any overlapping Listing local/parameter is protected. This is not a general
permission to assign synthetic values arbitrary register anchors.

The complete rendered family must survive fresh reattachment and machine-proof replay.
Name-only attachment is still a failure. The actual normalized graph is kept
under local trial diagnostics even when attachment fails.

The current diagnostic candidate is `00672F00`: the exact load at `00672F06`
from image word `00811958` feeds eleven dword fields at offsets `4..44`.
The observed prefix is 48 bytes; its first word remains unknown. This is a
candidate for preventing a neighboring cleanup prototype from imposing short
indexing, not evidence for changing that cleanup function or naming the global.
Actual probes rejected the vanished normalized COPY, then the synthetic
HighSymbol's non-register storage, then its non-replayable early dynamic hash.
Each refusal restored the exact accepted Program. The closed register-lifetime
alternative also refuses this candidate: the preceding indirect callback at
`00672F17` has no independently resolved preserved-register contract. It must
not be silently treated as a known direct call. No transport record was
accepted or persisted, and no new full-source run follows this refused probe.
The generic lifetime helper retains positive/negative contracts for partial
writes, call clobbers, missing edges, reentry and live/restored joins.

The early/late distinction follows Ghidra's own implementation:
[HighFunctionDBUtil](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.2_build/Ghidra/Framework/SoftwareModeling/src/main/java/ghidra/program/model/pcode/HighFunctionDBUtil.java)
builds dynamic storage for unique locals, while
[attemptDynamicMappingLate](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.2_build/Ghidra/Features/Decompiler/src/decompile/cpp/funcdata_varnode.cc)
attaches a name but does not retroactively propagate a new type. A successful
rename alone is therefore insufficient.

## Attachment and rollback

`st_library_private_prefix_trial.py` derives the records, fields and local
attachments from the sealed candidate facts plus current bound machine data.
The Java probe first reproduces the exact coupled candidate semantic hash.
Only then does it add temporary private records and local views. Existing
Program declarations, locals and physical types remain intact; the only
permitted type additions are the exact new records and their default-size
32-bit pointers. This is not permission to replace protected/imported types.

A late branch copy or disappeared initial load is not a naming anchor. The
probe uses a unique normalized hash of a surviving physical recursive `LOAD`
which belongs to the fully proved lifetime. Ghidra may propagate that view to
an adjacent synthetic loop copy without adding a second Listing local. The
offline verifier nevertheless requires **every rendered value in the complete
recursive family** to have the same exact proposed view after a fresh decompile.
A surviving name alone, a partially typed branch, or an unproved sibling fails.

The output seals before/after High facts and raw C, the attachment diagnostics,
the coupled/candidate/restored semantic hashes and the plan identity. The
outer runner additionally requires unchanged project-file bytes. Everything
stays under ignored `.st-local/`; the Program transaction always rolls back.

An attachment result is explicitly **not** ABI, full export, source compiler,
provider or persistent-application acceptance. The next control must apply the
exact coupled parameters/private locals plus these prefix views together,
then run the full game and affected-library controls. The original 19-error
SAPP baseline remains authoritative until those controls pass.

## Current verified probe

The exact replay covers `006C1BA0` and `006C1F90`: two independent 60-byte
prefix records and three persistent-in-the-transaction local attachments.
Both have a recursive word at offset zero and independently signed dwords at
`0x34` and `0x38`; no other bytes receive a semantic field claim. Both fresh
decompiles use the named fields instead of the rejected short-scaled arithmetic.
The second loop's synthetic cursor inherits the correct view from its anchored
recursive load, without a fabricated Listing anchor. All rendered values in
both families pass the exact reattachment/reproof check.

The experimental candidate fingerprint is
`d08204509a9a017b4fc649609d1b4b46b30a08ae87d23a1707a88d60374af756`.
It is not an accepted Program. The probe restores the accepted fingerprint
and the runner verifies unchanged project-file bytes. The cleanup boundary
still has its existing `short *` declaration and therefore an explicit boundary
cast; this probe supplies no evidence for changing that public declaration.
Full game/library export and compiler controls remain mandatory before this
coupled candidate can be accepted or persisted.

## Whole-game control

`library-private-prefix-source-trial` takes the same three arguments as the
attachment probe. It reproduces the coupled candidate and private prefixes
inside one rollback transaction, exports independent before/after corpora,
runs the ordinary export and ABI fixture gates, and then invokes the sole
source writer and warning-inclusive compiler for every game translation unit.
The before source must reproduce every accepted payload byte; the after source
retains the ordinary per-address readability and compiler nonincrease gates.
No phase receipt replaces the repository's accepted receipt.

The shared `STLibraryCorpusControl` owns copies and content guards only. It does
not own the Program transaction. Both trial facades seal the isolated output
and recheck the accepted corpus even on refusal. Plans bind the helper and all
transitive producers; Java compilation alone does not establish provider load
or successful execution.

The first combined export retains all 10,407 function entries, 5,035 bodies and
3,192 typed vtable slots, with no hard export or ABI-fixture error. It still
has two warnings requiring review: ten newly exposed generic field spellings,
and five additional `undefined` occurrences in total. The latter is not purely
cosmetic: `0054EEE0` loses its exact bulk-copy normalization and `00672F00`
inherits the adjacent cleanup helper's `short *` view. Successful attachment
or compilation alone must not promote this candidate. These remain bounded
presentation/private-lifetime obligations; the accepted Program and SAPP
19-error baseline are unchanged.

That full-source run was stopped during before-source rendering once the
presentation losses were identified. It has no completed compiler result.
Both Java phase receipts and semantic rollback are complete and sealed. The
after corpus manifest is
`fda4f18113ac8d5937c5c49e0869fa835f394d9ce6bd257c74cc7e217cd3e607`;
it is an experimental corpus, not the accepted game manifest.

`corpus_presentation_gate.json` now rejects these losses **before** source
generation: total undefined occurrences must not grow, and normalized
`bulk_byte_copy` occurrences must not disappear at any stable function address.
An extra fold in another function cannot compensate. These checks supplement
the ordinary export/readability gates; they infer no types and accept no ABI.
The saved experimental corpus is a negative control: 14,577 → 14,582 undefined
occurrences and one lost fold at `0054EEE0`.

The pointer-step spelling parser now distinguishes element increments from
explicit integer-address byte increments. It accepts the exact
`p = (T *)((int)p + 4)` word step and verifies a direct `p = p + n` against the
declared pointee width. Copy and zero loops use the same check; foreign roots,
changed cast types, unknown widths, overflow and mismatched steps are refused.
Program-free integration tests run the complete two-loop exporter pass, not
only the increment matcher. This is an exporter implementation fix, not yet a
new accepted corpus. The `00672F00` private record view still requires proof and
attachment; do not repeat or promote the unchanged combined candidate.

Validation of this tooling checkpoint: 528 public Python/process tests, all
131 Java sources, pure Java contracts, and complete Program-free exporter
copy/zero integration tests pass. The early presentation gate reproduces the
two expected refusals from the sealed experimental corpus. These tests do not
replace the pending fresh coupled export and complete compiler controls.

### Next bounded callback frontier

Discovery from accepted instruction/reference exports narrows the callback
which refused the `00672F00` register lifetime. The load at `00672F12` reads
`0081194C`; its slot `+4` is called at `00672F17`. The two non-restoration
external inputs of `00672B60` pass table `007D3FA8`, while the recursive input
passes the current global. That routine stores its second incoming word into
the global and saves the old word in the private frame's `+8`; `00672F00`
restores that saved field. The recorded table cell `007D3FAC` targets
`006C8E20`, a FIO wrapper already present in the larger read-only frontier.

These are discovery witnesses, not an accepted unique callback target. A
general rule must close all incoming/table-write/restore flows, validate the
actual image cell and aliases, and prove normal-return register preservation
through the wrapper's callees. Its current convention/name cannot provide
that proof. Do not add the example addresses to a preservation allow-list or
rerun the unchanged refused private-lifetime trial merely from this note.

The current accepted-snapshot frame engine still refuses `006C8E20` at its
direct call to `0072EA90`. That CRT body has an INT3 assertion path plus calls
to other CRT helpers; its raw CFG has no complete normal-return contract.
The wrapper's error path also calls `006A5E40`, whose longjmp boundary remains
unclosed. Resolving the recorded table cell alone therefore cannot authorize
the private EBX lifetime. This discovery uses the existing broader read-only
frontier; it neither enlarges the 26-member library selection nor accepts a
unique dynamic callback target.
