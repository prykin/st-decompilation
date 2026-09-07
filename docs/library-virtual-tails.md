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
- `machine/continuations/`: independently bound session-only High CFG/token
  facts for terminal table targets, without exported C bodies;
- `continuations.tsv`: exact one-byte INT3 continuation proofs;
- `entry_register_kills.tsv`: exact pre-use volatile-register definitions;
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

The destination chains end at `0056C750` and `006E36E0`. The original raw CFG
cleanup control refuses their resumable INT3 paths. The separate continuation
capture now proves **8 exact traps across 11 terminal table targets**, including
both delegated functions. It validates the same output-free session callback
and exact High successor as the quarantined breakpoint projection; the target
list derives from actual table-cell chains, not source names or an address list.
Missing/duplicate traps, modified source signatures, foreign targets, invented
accumulator outputs and changed/missing High successors are hard failures.

Only after this independent proof does the normal-return audit traverse those
exact edges in a private copy of the instruction table. Both delegated targets
then have unanimous **RET 0** cleanup across their two reachable return sites.
The original `raw_cleanup` refusal remains alongside the new evidence. This is
not proof of termination, exception behaviour, source `void` or a shared return
ABI. Receiver-table origin, incoming domains and complete return-consumption
obligations remain review-only. No instruction, flow override, prototype, field
or selected-library membership is changed.
There are zero mutation proposals: SAPP remains at 14 errors / 64 warnings,
20/26 passing TUs, and no recovered Windows archive is accepted by this audit.

Two independent read-only headless captures have byte-identical full audit
manifests. All 562 public/container tests and Java neutral contracts pass;
the real Ghidra provider also executes the new collector. The accepted game
source remains eligible for exact 339-file reuse. These checks validate this
inspection layer, not the deferred callable ABI repair.

The continuation follow-up passes all 596 tests and compiles all 134 Java
sources. The real provider executes the new collector read-only, and an
independent verifier reproduces the eight High-CFG proofs and both cleanup
facts. The accepted 339-file game source remains reusable with the same
receipt/producer/input/payload bindings; no recompile or source rebind is
justified by this separate inspection-only producer.

The preceding continuation-only checkpoint had two fresh headless captures
with the same complete audit manifest,
`db42e48fafd1a670982c476457620dcc8b79c88e6354eecca14ce7d04aab11de`.

The entry-prefix follow-up adds 17 independent EAX/ECX/EDX input-kill facts.
Ordinary fixed `ADD/SUB ESP, imm` and another register's self-zero no longer
hide a later exact volatile definition. Dynamic/partial stack changes, saved
or forwarded input bits, branches, calls and unknown instructions still refuse
that proof. Both delegated targets kill incoming EAX and EDX before any read;
ECX is genuinely transported into their receiver spill. This is not a complete
argument list: nonvolatile state, stack aliases, receiver provenance and return
domains remain separate obligations. All 597 tests pass; the ordinary output
audit still retains its six composed call frontiers and 14 compiler errors.
