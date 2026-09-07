# Calling-convention transport into C++

Ghidra's C printer can omit the Program's default `__stdcall`. Clang-cl's
default is not that Program default. A successful Linux syntax audit does not
catch the difference: the compatibility header deliberately erases those
attributes outside the Microsoft compiler environment.

Source assembly now retains the exact exported `calling_convention` on both
the own definition and its declaration. The game and quarantined library
writers use the same narrow rule. It changes no return type, argument, storage,
body operation, Program fact or library ownership. An explicit disagreement
fails; an unknown/custom Listing convention is not inferred from names or
compiler diagnostics. Callback parameter conventions cannot masquerade as the
own convention. Nested return declarators require separate review.

```sh
python3 tools/st_source_convention_audit.py \
  --source <candidate-source-tree> --baseline <accepted-source-tree> \
  --report <ignored-controls>/source-conventions.json
docker/run.sh windows-toolchain-check --coff-only
```

The audit checks the accepted receipt, corpus/Program binding, manifest payloads,
and complete address coverage of game definitions and declarations. Its JSON
summary binds a full address-stable TSV. Unknown contracts remain `review`;
missing or contradictory known attributes are `conflict`. This is a transport
check, **not** independent recovery or acceptance of every Listing ABI.

The optional delta gate permits only insertion of a missing metadata-bound
attribute and the resulting producer/file digests. All other bodies, types,
casts, fields, audit payloads and function identities must remain exact. The
ordinary tooling byte-equivalence gate is unchanged and correctly rejects this
intentional ABI-transport delta. Compiler and readability gates still apply.

The native fixture builds headerless synthetic declarations and definitions
through the same transport rule, checks actual i386 symbols, ECX/EDX and `RET`
cleanup, and repeats the build byte-for-byte. A negative variant removes
`__stdcall`: it still compiles, but its cdecl symbol and `RET 0` must fail the ABI
control. These fixtures cannot supply game/library symbols or satisfy CRT debt.

## Explicit unresolved boundary

The predecessor has 1,165 exported bodies missing `__stdcall` and the same
1,165 generated declarations. One additional cdecl declaration loses its
attribute during unsized fallback assembly. These are source transport bugs.

Another 105 callee-cleaned declarations have already become `(...)` through
the existing unsized-prototype fallback. Adding `__stdcall` to varargs does
not restore callee cleanup; a compiler may ignore it. The audit therefore
retains this exact fallback as review debt requiring machine arity proof.
It must not be advertised as a native ABI-complete declaration. The 405
unknown Listing conventions remain a separate unresolved set, including 146
exported bodies. This work does not manufacture prototypes for either group.

Source changes must be generated into an ignored candidate first, pass the
full warning-inclusive game controls, and revalidate dependent library epoch
bindings through their owning writers before publication. Frozen library debt
and the Program snapshot must not be replaced merely to clear a stale digest.

## Accepted checkpoint

The accepted source manifest is
`039372cd86cee3692fcf3c0268b242f9aba18b25d7a193b5dae06b492f928a72`.
The audit covers 14,786 matching declaration/definition rows and 656 explicit
review rows, with no known-convention conflict. Its complete address queue is
`recovery/ST.exe/source_conventions.tsv`. The 339-file delta changes 63 TUs and
the function header only through exact convention insertions; remaining changes
are producer metadata. The ordinary byte-equivalence control correctly refuses
the changed header rather than being weakened.

All 328 game TUs compile with zero errors. The warning-inclusive diagnostic
file is byte-identical to the predecessor (1,477 existing warnings). All 448
public tests pass. The native COFF control repeats seven artifacts exactly and
rejects the missing-convention case despite its successful compilation.
The SAPP projections retain their original compiler debt: the final resumable-
INT3 projection remains 18/26 TUs, 19 errors and 64 warnings. Four SAPP bodies
and their declarations receive the same missing-stdcall repair. Frozen baseline
files remain unchanged. The verified Program/snapshot fingerprint remains
`c4cb73b9e7eb4f9456c4aaa2f2a5d83740c050050ae22cc5bb2332da0f8b5c14`.
This checkpoint does not finish Q-066 or build a recovered library archive.
