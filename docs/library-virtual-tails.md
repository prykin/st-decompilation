# Physical table and virtual tail-transfer audit

```sh
caffeinate -dims docker/run.sh library-virtual-tails LIBRARY_OURLIB_SAPP
python3 tools/st_library_virtual_tails.py verify --repo <repo> \
  --scope <repo>/recovery/ST.exe/libraries/OURLIB/SAPP
```

This Q-066 inspection follows the current scoped breakpoint compiler audit.
It neither applies a prototype nor treats a nominal table type as ABI proof.
The original selected library members stay unchanged; additional table targets,
exact alias chains and their recorded callers are read-only inspection targets.

Compiler diagnostics select non-callable member expressions. Their exact
Clang member paths and current physical datatype paths select candidate image
tables. This is discovery only: matching names, types or geometries do not
establish the receiver's runtime table family. Recorded DATA references expand
the inspection to other image tables containing the same exact thunk/target
family, then include their neighboring function cells and recorded callers.

`STLibraryEvidenceAnalyzer` recaptures the selected instruction, reference and
declaration surface without decompilation. `STLibraryTableCells` independently
checks the current semantic Program fingerprint and reads each complete
initialized four-byte image cell. The actual word, table extent, datatype path
and entry target must agree with the bound plan. The wrapper verifies unchanged
project-file bytes across the read-only session. Raw instruction bytes, local
paths and execution timestamps are not published.

The first machine rule deliberately accepts only this exact complete function:

```text
MOV EAX, [ECX]       ; alternatively EDX, explicitly recorded as clobbered
JMP [EAX + slot]
```

Both loads are dword-wide, ECX is unadjusted, the slot is a nonnegative multiple
of four, and the complete two-instruction body has one contiguous fallthrough
followed by a terminal computed jump. Receiver clobbers, nonvolatile temporary
registers, extra instructions, foreign roots, partial widths and flow overrides
which change that contract are refused. Every recorded alias must separately
reproduce one exact direct `JMP` and one matching raw instruction `BRANCH`
p-code operation, without register effects; an adjusted thunk cannot borrow
this proof. A Listing `CALL_RETURN` flow override is recorded analysis state,
not a change in the underlying JMP. It cannot replace the raw proof or establish
a return contract.

This proves a transfer, not a source return type, calling convention or owner.
The destination slot remains responsible for its incoming-register, argument,
return and preservation contract. The audit records actual destination chains
for each candidate physical table and independently complete RET-cleanup facts
where available. A discarded call result cannot establish `void`; a neighboring
generic signature cannot establish a concrete prototype.

Outputs live under the selected scope's `virtual_tail_audit/`:

- `plan/`: complete deterministic discovery, exact cells and read-only scope;
- `machine/`: fresh scoped facts and independently read image cells;
- `tails.tsv`: exact complete tail-transfer proofs;
- `delegations.tsv`: per-table destination/alias/cleanup facts and ABI refusals;
- `summary.json`, `manifest.json`: bound inputs, producer and full file inventory.

Publication and verification replay discovery and machine rules. The verifier
rejects changed cells, aliases, summaries and acceptance flags. All results
remain `audit_only`, `abi_accepted=false`, `automatically_applicable=0`.
Physical slot repair is a subsequent reviewed transition with its own ABI,
game/library source, compiler and readability controls.

## Current verified result

The read-only capture includes 123 functions and 31,619 instructions while the
library selection remains the original 26 SAPP bodies. It reads all 14 selected
function cells across two physical tables. One exact two-instruction bridge,
`0056A820`, delegates slot `+8` to slot `+4` of the same receiver. Both table
chains reproduce their raw direct-JMP aliases independently, including the
alias whose Listing flow is annotated `CALL_TERMINATOR`.

The destination chains end at `0056C750` and `006E36E0`. The complete cleanup
rule refuses both CFGs at their resumable INT3 paths; blank cleanup columns are
not evidence of zero argument bytes. Nor does the current `void`/generic
Listing return pair prove one shared source return ABI. Receiver-table origin,
incoming domains and complete return-consumption obligations remain review-only.
There are zero mutation proposals: SAPP remains at 14 errors / 64 warnings,
20/26 passing TUs, and no recovered Windows archive is accepted by this audit.

Two independent read-only headless captures have byte-identical full audit
manifests. All 562 public/container tests and Java neutral contracts pass;
the real Ghidra provider also executes the new collector. The accepted game
source remains eligible for exact 339-file reuse. These checks validate this
inspection layer, not the deferred callable ABI repair.
