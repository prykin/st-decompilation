# Receipt-bound library scope and evidence quarantine

This is the bounded Q-061 audit layer, following the Q-060 linker inventory.
It does not recover or compile library bodies, change the Program, or reopen
Q-057–Q-059. A passed audit means that selection and evidence accounting are
valid; it does **not** mean that the selected library's ABIs are accepted.

## Run

```sh
docker/run.sh library-scope LIBRARY_OURLIB_SAPP
python3 tools/st_library_scope.py verify \
  --output recovery/ST.exe/libraries/OURLIB/SAPP
python3 -m unittest discover -s tools -p 'test_st_library_scope.py'
```

On macOS wrap the Docker command with `caffeinate -dims`. The runner holds a
shared project lock, opens Ghidra with `-readOnly -noanalysis`, computes the
accepted semantic fingerprint, and verifies the project files byte-for-byte
before/after. It does not invoke the decompiler. Intermediate plans and raw
logs remain in ignored `.st-local/library-scope.*/`; the published audit has no
execution timestamps, host paths, database universal IDs, original instruction
bytes or object files.

The command requires an existing verified `link_surface` inventory. It fails
on a stale receipt, changed source/input file, Program mismatch, altered
selection, ambiguous membership or incomplete machine evidence. No existing
recovery analyzer is automatically enabled for libraries.

## Selection is not permission to modify

Selection requires both an accepted entry/source dependency witness and exactly
one current `LIBRARY_*` tag. Directory names and recovered symbol names never
select members. Other members remain listed with rejection reasons; absence of
an entry witness is not dead-code proof.

One exact family is `scope=library:OURLIB_SAPP`. Several command arguments
create a `library-set` with a deterministic set identity. Selection is always
regenerated from the inventory: there is no manually editable `apply=1` list.
`STLibraryScope` is the shared Java preflight contract. It verifies the plan's
Program binding, file digests, exact selected addresses and current ownership.
It grants no mutation authority. Future scoped analyzers must explicitly opt in
and apply their own evidence and protection checks; future appliers additionally
need accepted proposal/ABI receipts.

Inspection includes selected functions, their exact incoming and outgoing
function boundaries, full recorded thunk chains and adjacent referenced data.
Boundary functions are read-only evidence, not implicitly selected bodies.
Recorded transitive runtime frontiers are retained without expanding the scope.
Named future artifact roots are declared in `scope.json`; no empty library
source/decomp trees or fake body receipts are created at this audit stage.

## Evidence trust is separate from mutation protection

`machine/functions.tsv` records **symbol source** and **signature source**
separately. `machine/slots.tsv` records each return, parameter, auto-parameter
and local's source, exact storage and current type. Recursive datatype
definitions, members and uses are inventoried separately, including ordered
callback arguments, calling conventions, array extents and enum values. These
are current database facts, not independently validated semantic facts. This prevents a
`USER_DEFINED` function name from validating an unrelated return or parameter.

The shadow policy deliberately fails closed:

- An exact PE IAT-to-external bridge proves import identity, not its prototype.
- Direct embedded names/source paths provide limited binary provenance, not
  full function-name or signature proof.
- Raw instruction/p-code anchors and complete reachable RET paths can prove
  callee cleanup bytes. That fact alone does not prove register arguments,
  semantic types, return width/domain or full caller consumption.
- A source flag, nominal type, archive, geometry, comment or `RECOVERED_*` tag
  alone never becomes a trusted ABI anchor. A current replay adapter must
  validate the exact producer receipt and independent evidence before that
  fact can be promoted in a later stage.
- Protected Listing state is retained, including legacy/unproved values. A
  shadow rejection is not an apply proposal or permission to clear protection.

This first audit does not replay the old prototype engine with weakened
guards. Unproved semantic facts are quarantined, while independent narrow
machine facts remain available for later bounded inference. No zero-change
counter is presented as evidence that library recovery has converged.

## Results

The deterministic family directory contains:

| Artifact | Contract |
| --- | --- |
| `scope.json`, `binding.tsv`, `selection.tsv` | Accepted input binding, exact candidate addresses and disabled mutation mode |
| `members.tsv` | All classified members, selection and rejection reasons |
| `inspect_functions.tsv`, `inspect_globals.tsv` | Exact read-only inspection boundary |
| `dependencies.tsv` | Addressed incoming, outgoing and internal dependency witnesses |
| `frontiers.tsv` | Direct/transitive computed, dynamic, unclaimed and unmapped review boundaries |
| `machine/` | Current Listing signature/storage/type state, raw instructions and p-code, references and limited string evidence |
| `shadow_audit.tsv` | Per-symbol/signature/slot protection, evidence disposition, partial shadow fact and refusal reason |
| `type_audit.tsv` | Recursive types, current users and explicit refusal to treat geometry as evidence |
| `component_audit.tsv`, `global_audit.tsv` | Every observed component/global with current ownership and a separate refusal reason |
| `machine_facts.tsv` | Reachable CFG/RET-cleanup facts and unresolved exits |
| `registration_review.tsv` | Exact data-to-code boundary references, separated into entry and interior-code pointers; no guessed initializer order |
| `startup_witnesses.tsv`, `dynamic_import_review.tsv` | Entry dependency paths and exact dynamic-import edges; neither proves initialization order or runtime lookup names |
| `policy_sites.tsv` | Hash-bound lexical inventory of `USER_DEFINED` sites in all analyzers; potential trust shortcuts remain review items |
| `summary.json`, `manifest.json` | Actual counts and complete input/tool/output binding; receipt written last |

The policy scan is a discovery inventory, not Java interprocedural analysis.
In particular, `trustedParameter`/`trustedReturn` shortcuts in the existing
prototype analyzer are not silently changed in the accepted application mode.
That analyzer remains disabled in library scope until its inputs can be
validated by a current independent evidence receipt.

## Accepted audit snapshot

Inputs remain the Q-057–Q-059 accepted Program and the Q-060 inventory:
Program `03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`,
corpus `f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`,
source `61783544f94bb833e902b34ef2b5c96d347db93e1dc34903319993af01ab6bdb`.

| Measure | SAPP audit |
| --- | ---: |
| Selected / classified family members | 26 / 39 |
| Additional read-only boundary functions | 85 |
| Exact distinct outward dependencies | 66 |
| Inspected Listing instructions | 31,096 |
| Recursive datatypes / components | 831 / 2,496 |
| Referenced global review rows | 60 |
| Symbol/signature/slot shadow rows | 1,485 |
| Protected rows, whole inspection / selected functions | 309 / 109 |
| Selected signature sources: USER_DEFINED / ANALYSIS | 19 / 7 |
| Independent complete-CFG RET-cleanup facts | 33 |
| Accepted full signature/type inference anchors | 0 |
| Direct unresolved computed transfers | 24 |
| Transitive unresolved computed transfers, including direct | 78 |
| Transitive dynamic-import / unclaimed-code frontiers | 2 / 2 |
| Lexical source-flag sites / potential trust shortcuts | 56 / 10 |
| Data-to-code evidence edges: entry / interior target | 60 / 24 |
| Dynamic-import binding/call edges | 16 |

The 1,485 shadow rows comprise seven independently bridged PE import identities,
71 binary-provenance-only symbol rows and 1,407 unproved semantic/name rows.
These counts do not mean that every current type is wrong. The audit refuses to
promote protected state or a recovery tag into a fresh independent proof.
Likewise, zero accepted ABI anchors is not an exhausted-recovery claim: replay
of current evidence and bounded machine inference are the next work.

Both dynamic frontiers are `LoadLibraryA`/`GetProcAddress`; their transitive
reachability does not identify the runtime DLL or exported name. Entry and
interior-code pointers remain distinct, preventing switch-table targets from
being misreported as constructors or callbacks.

Validation: all 106 Java sources compile against the pinned Ghidra/JDK; all
208 Python tests pass (14 scoped-audit fixtures). Real repeated read-only
generation is byte-identical, input/output bindings verify, and the source
project is unchanged. Accepted corpus/source/packed-Program hashes are unchanged.

## Follow-on stage

Q-062 adds the first receipt-bound **reference-body export** for selected SAPP
members; see [library-reference.md](library-reference.md). Its separate C/ASM,
source and debt manifests materialize the reserved roots without changing this
original audit-only scope contract or trusting quarantined signatures.
Introduce evidence replay adapters one fact at
a time with fixtures; do not enable all existing library-skipping analyzers.
Only then accept scoped mutations or a library ABI/body acceptance receipt.
The reference integrity manifest is not such an acceptance. COFF/MSVC provider
acceptance, CRT replacement, image-data definitions and linking remain separate
stages.
