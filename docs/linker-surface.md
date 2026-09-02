# Receipt-bound linker surface

This is the first bounded post-recovery stage (roadmap steps 5–6), not a
link-clean executable or a new semantic-recovery pass. Q-057–Q-059 stay closed.

## Reproduce and verify

```sh
docker/run.sh link-surface
python3 tools/st_link_surface.py \
  --machine recovery/ST.exe/link_surface/machine --verify-only
python3 -m unittest discover -s tools -p 'test_st_link_surface.py'
```

On a direct macOS host, wrap long runs with `caffeinate -dims`. The Docker
command holds the project read lock and opens Ghidra with `-readOnly
-noanalysis`. `STLinkSurfaceAnalyzer` computes the existing semantic fingerprint
and enumerates Listing references, complete function ranges, defined data,
thunks, computed flows, external locations, PE entry/TLS roots, PE import cells,
and image-data HIGHLOW relocations. It does not invoke the decompiler or change
the Program. Nested external namespaces are included; an external location's
`associated_address` is **not** assumed to be its IAT cell.

`st_link_surface.py` refuses an unaccepted receipt, a different Program, a
changed source/input file, or stale analyzer evidence. It joins the machine
ledger to address-authoritative call relations and generated source symbols.
The result manifest binds every output file, the generator, machine evidence,
accepted receipt, corpus inputs, and source manifest. No wall-clock values,
machine-local paths, original image bytes, or object binaries are published.

The object probe (included in the Docker command, optional for the offline
Python consumer) reuses the existing Clang ILP32 syntax-audit profile
with object emission at `-O0`, function/data sections, and no PIC/PIE. Object
files and raw compiler output remain under ignored `.st-local/link-object-probe`.
Only deterministic symbol/diagnostic ledgers are copied into the inventory.
The cache is bound to the source manifest, probe, compile-audit implementation,
compiler version, and ledger hashes. This is an **ELF32 discovery probe**, not
proof of Windows COFF decoration, MSVC runtime compatibility, or successful
linking. No missing provider is fabricated.

## What each result means

All published results are under `recovery/ST.exe/link_surface/`:

| File | Meaning |
| --- | --- |
| `manifest.json` | Input/output binding; written last |
| `summary.json` | Snapshot counts, roots, limitations and frontier totals |
| `symbols.tsv` | Function, external and image-storage identities; category, retained library tags, provider disposition, closure witness |
| `edges.tsv` | Exact dependency kind, source/target addresses and anchor; retains direct entry and thunk identity |
| `frontiers.tsv` | Computed, dynamic and unmapped dependencies without a closed target proof |
| `library_families.tsv` | Every accepted `LIBRARY_*` family, excluded count, included member addresses and outward dependency count |
| `imports.tsv` | Original PE IAT cell, DLL/name, external identity and closure disposition |
| `source_surface.tsv` | Actual generated address/extern identifiers; body versus potential header use |
| `object_surface.tsv` | Undefined-symbol union, cross-object resolution and remaining provider categories from the ELF32 probe |
| `object_diagnostics.tsv` | Addressed object-probe warnings, retained as discovery rather than type/ABI evidence |
| `machine/` | Complete read-only address evidence, including PE imports and relocations |
| `objects/` | Bound symbol and per-TU diagnostic evidence; no `.o` files |

The closure root is the image's PE32 `AddressOfEntryPoint`, plus TLS roots if
present. No manually chosen game address, debug name, startup scenario, or
assumption about an unavailable backend cuts the graph. Every included node has
a deterministic shortest predecessor witness. Traversal includes all recorded
branches, complete thunk chains, referenced data-object members and stored
function targets. It can consequently include shutdown, error paths and
callbacks not exercised during a particular launch.

- `entry_observed`: reachable through recorded machine/data/call edges.
- `source_required`: additionally required by an address/extern symbol used in
  a reached generated body. A table *type* name is not a global value use.
- `not_observed`: no path in this evidence graph. This is **not** dead code.

An exact fixed IAT transfer is resolved to its PE import. A finite computed jump
whose destinations are all internal to the same function is not an external
link boundary. `INT3` is not a callable dependency. Remaining computed flows
are retained even if the current decompiler gives them a readable member-call
spelling: typed ABI does not prove the complete runtime target set.

The fixed point is exact for the recorded edges, but **not a complete or
path-feasible runtime reachability proof**. Indexed addressing beyond one
defined object, dynamically registered callbacks, resources and
`GetProcAddress` still require bounded evidence. No unvisited function is
classified as proven unreachable. Image-resident constants and mutable objects
keep separate categories; callback/table roles supplement rather than erase
their function/library ownership.

The full PE import table is inventoried separately from entry-used imports.
The Windows loader needs all original static imports before entering an
untouched donor image. The 161-import observed subset is a dependency view for
a future **rebuilt** target with a newly selected import table, not permission
to launch the original PE without its other DLLs.

The object union is likewise not the minimal executable link: whole translation
units and O0 inline helpers expose more symbols than section garbage collection
may retain. Windows names/providers remain the next build boundary. Neither
names nor successful object generation authorize type, ABI, CRT ownership or
library-classification changes.

## Next bounded stage

Implement roadmap step 7: receipt-bound **library-scope selection and evidence
trust audit**, initially for the startup-facing `LIBRARY_OURLIB_SAPP` family and
its exact outward dependencies. Select member addresses from this inventory,
not by directory or namespace name. Produce the family manifest and the shadow
ledger for legacy protected symbol/signature/type anchors; do not use bare
`USER_DEFINED` as evidence and do not remove protection.

In the same bounded audit, partition the startup CRT initializer/callback and
dynamic-import frontiers needed by that family. Do not assume that the current
observed closure is sufficient to omit the other families. No bulk body export,
CRT substitution, SDL3 backend, or attempt to fix every unresolved symbol is
part of the completed inventory stage.

## Accepted inventory snapshot

Bound Program: `03c7a704cf53b541b1a04f45b46defa235c3ddcbf83e6ad40348b38c6383ce64`.
Corpus: `f4d5ba156d5fcaa65aa2a0428699870f67122d45ee39c1d5651dae51e8e6c512`.
Source: `61783544f94bb833e902b34ef2b5c96d347db93e1dc34903319993af01ab6bdb`.

| Measure | Result |
| --- | ---: |
| Image/function/external storage identities inventoried | 123,645 |
| Machine-only entry closure | 2,942 |
| Closure including reached source symbol requirements | 2,948 |
| Game bodies in closure | 558 |
| Thunk entries in closure | 282 |
| Excluded library bodies in closure | 427 / 1,546 |
| Of these, `LIBRARY_MSVCRT` | 250 |
| Other excluded static-library bodies | 177 |
| External imports in closure | 161 |
| PE imports, whole image | 283 / 16 DLLs |
| Open computed transfers in closure | 481 |
| Dynamic resource/import boundaries in closure | 3 |
| Unclaimed executable reference targets in closure | 23 |
| Unmapped reference targets in closure | 4 |
| Proved unreachable symbols | 0 |

The original PE entry is `007336F0`; no TLS callback root is present. Its
recorded path reaches `STAppC::InitApp` at `0056ADC0`. The included library
families are not a demand to recover all their members: for example, DDX is
43/86, SAPP 26/39, FMM 15/17, MFCFNT 13/35, DB 11/11, MF32INT 9/21, MFSPR
8/12, MFIMG 5/26, WGR 4/11 and SND 4/18. JPG currently has no recorded path;
that is not proof it can be omitted at runtime. See the complete family ledger.

The object probe emitted all **328/328** ELF32 objects with zero errors.
Across the whole object set it found 6,792 distinct undefined symbol spellings;
534 are defined by another emitted object and 6,258 still require a provider.
These whole-object numbers are **not** the minimal startup unresolved count.
The largest group is 3,148 thunk identities, followed by image-backed data.
There are no unclassified object symbols: image identities retain their
category, and 12 compiler/generated-runtime support symbols have explicit
non-image identities and unselected provider contracts.

The probe also retained **1,477 warnings**, including 208 `-Wfortify-source`,
547 `-Wpointer-to-int-cast`, 388 precedence and 199 out-of-range-comparison
warnings. The accepted syntax audit's zero-warning report filtered warnings;
it was not evidence that Clang emitted none. This new warning-visible probe
does not by itself prove a Q-057/Q-059 regression. No warnings were suppressed
or “fixed” with casts, stubs, whole-local retyping, or source edits. Their
addressed ledger remains a later bounded validation queue.

Validation: 104 Java scripts compile against the pinned Ghidra/JDK; 194 Python
tests pass, including eleven inventory tests for hash binding, tampering, cyclic
closure, IAT-versus-dynamic calls, source type/value separation, object symbols
and diagnostics. A second real-snapshot generation is byte-identical. The
accepted Program/corpus/source files remain unchanged. TSV fields are quoted
so a legitimate empty final column does not create Git whitespace errors.
