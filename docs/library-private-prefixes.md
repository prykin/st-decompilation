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
