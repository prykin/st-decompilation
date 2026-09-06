# Shared pointer-storage parameter trials

Run the diagnostic-rooted, **rollback-only** Q-066 probe:

```sh
caffeinate -dims docker/run.sh library-parameter-trial LIBRARY_OURLIB_SAPP
```

This command stages a derived plan, decompiles both sides of a temporary
transaction, runs the existing ABI fixture gate and restores the exact Program
fingerprint. The outer runner requires unchanged project-file bytes. No
parameter applier or promotion is provided. Structural success is not a
compiler/provider receipt.

## Machine evidence is not a public array contract

`st_x86_parameter_domains.py` follows path-sensitive entry-word identities over
complete call-free CFGs. Exact whole-register copies retain identity; full
overwrites kill it. Partial writes, scalar/arithmetic domains, reused incoming
slots, post-alias-write reloads, calls and unknown effects remain review. A
memory destination never redefines its base register. A scalar branch cannot
vanish at a CFG join. EAX forwarding at RET is recorded, not used to infer a
new return ABI.

A dereferenced load proves an address-bearing word. An exact store of an
independently dereferenced word is another pointer-storage seed. Only then may
an exact load/store chain carry that role back to another incoming word.
Competing scalar/partial/unknown stores cancel the coupled family. Geometry,
names, current nominal types and `USER_DEFINED` do not establish this role.

These facts license a rollback hypothesis, not an unbounded C array type.
The probe uses existing neutral `void *` / `void **` representations and creates
no datatype. One pointer-bearing word does not prove that every following word
in its containing object also holds a pointer. The trial must expose unwanted
propagation in callers.

All recorded direct callsites and containing machine bodies are inspected.
Non-call references, missing callers, custom/variadic/thunk signatures and
protected declarations refuse candidates. A nonzero immediate becomes an
image-address witness only when every independently proved first-level callee
access fits one readable non-executable image block, writable for stores.
Other caller origins remain explicitly unknown.

## Shared controls

The Java parameter probe shares transaction, declaration dump, physical-type,
trap and fingerprint controls with `STLibraryReturnTrial`. Python shares
whole-Program coverage, fresh body controls and exact High call/return anchors.
Only the exact proposed parameter types may change: names, storage, returns,
locals, ownership and unrelated declarations remain unchanged.
`Parameter.getSource()` is the parameter symbol/name source, not a separate
datatype-source flag; datatype application must not fabricate a name change.

Plans bind producer bytes/dependencies, accepted Program, machine files and
image map. Stale plans fail before the trial. Readability rejection is reported
after the remaining structural checks; it still fails the command and cannot
authorize persistence. Full controls and `parameter_gate.json` remain in
ignored `.st-local/library-parameter-trial.*/`. Frozen debt is never replaced.

## Current result and next boundary

The scan inspects 36 incoming words. Four coupled hypotheses cover two helpers,
47 callsites and 54 decompiled functions per control. The 94 caller transport
rows retain 77 unresolved origins, seven stack addresses, six image addresses
and four stack-word values. This is recorded-site coverage, not a complete
caller-domain proof.

The isolated scalar-to-pointer change in `006B9910` was rejected: two generic
locals and invalid pointer/word assignments appeared inside the helper.
The coupled experiment also exposed `0054EB20`: public `void **` propagation
reinterprets following count/payload words as pointer-array elements and creates
a generic copy cursor. Changing a source-generator cast is not the fix.

The accepted Program, corpus, source and packed checkpoint remain unchanged.
SAPP stays **18/26 TUs, 19 errors, 64 warnings**; Q-066 is not complete.

Validation: 431 public tests and all 126 Java sources compile/pass; the real
Ghidra provider executes both controls and confirms the exact rollback. The
final rejection lists both affected addresses after all remaining structural
checks. The outgoing-effect replay keeps every prior table unchanged (only its
producer binding changes), and the accepted 339-file game tree passes its
receipt/producer/input/digest reuse check. No fresh game compile is claimed for
the rejected candidate.

Next, keep heterogeneous node boundaries neutral and prove a **private exact
link-slot/prefix view** inside the helper, without propagating a pointer-array
interpretation into caller count/copy lifetimes. A safe candidate then needs
complete shared game/source compiler controls as well as the 26 library TUs,
before persistent application or a composed acceptance epoch.
