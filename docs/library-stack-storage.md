# Neutral library stack storage

This Q-066 source-projection layer repairs a concrete storage error, not a
prototype or semantic record. `st_library_stack_views.py` is replayed by the
existing library-view verifier and consumed only by the sole source writer.
It is automatic inside `library-views` and `library-breakpoints`; no address
selection or hand-written message type is used.

## Exact admission rule

- An existing `undefinedN[]` carrier is smaller than its complete rendered
  zero loop. The carrier's word width stays unchanged.
- A single-entry machine chain supplies the exact ECX count, zero EAX and
  negative EBP-relative EDI root immediately before REP STOS of that width.
- The ordinary EBP frame, all rendered buffer-address uses, raw STORE width,
  High zero STORE and forward pointer PHI/backedge agree on those exact bytes.
  The existing zero loop is retained, including its direction interpretation;
  this layer does not repair DF semantics.
- The resulting footprint ends exactly at the next distinct stack object.
  Both Listing extents and larger concrete High declarations are barriers.
- Every contained local is unprotected generic storage, wholly inside the
  footprint. Every source use must be a standalone non-escaping scalar store
  with exact matching stack SSA, raw machine offset and width. It becomes an
  `STLibraryView` of the carrier, not a separate C++ object.
- Another cursor lifetime, partial/protected overlap, missing token, adjusted
  root, address-taking, compound expression, ambiguous frame or multiple zero
  spans for the same buffer refuses the whole bundle. No partial declaration
  change is emitted when a contained view cannot be proved.

The `undefined4[8]` spelling is a neutral 32-byte machine-word carrier. It does
not assert that the original object was an array, a message, or eight semantic
integer fields. No Program datatype, ABI parameter, call argument or recovery
ownership changes. Source line counts are retained for diagnostic anchors.

## Current scope and validation

The exact rule finds two 32-byte carriers in the 26-member SAPP selection:
`006E5580` and `006E5D90`. Each had been rendered as a 16-byte carrier. Three
separate scalar locals lie inside those same physical bytes and are represented
as shared-storage stores instead. That produces eight atomic source edits:
two extent declarations, three removed duplicate declarations, three exact
subspan stores. Addresses are report identities, not implementation rules.

The raw decompiler C and Program remain untouched. The accepted game must pass
the 339-file source-equivalence gate; the separate library projections retain
their frozen compiler controls and per-address nonincrease policy. The dedicated
negative tests cover frame changes, mid-chain entry, missing raw widths,
different stack/SSA roots, backwards cursor steps, larger neighboring objects,
protected data, escaped assignment values, cursor reuse and overlapping edits.

One surviving argument diagnostic mentions the carrier extent. Its `[4]` to
`[8]` spelling change is compared only through the replayed zero-span proof
and the same exact machine argument anchor in both raw/projection token sets.
The parameter type, scalar width, alias spelling, severity, diagnostic kind
and full remaining message must be identical. Bare arguments only; changed
domains, casts, expressions, ambiguous anchors and extra diagnostic occurrences
still fail. Both original messages and the proof anchors are retained in the
gate report; the actual diagnostic and frozen baseline are never rewritten.
That error remains open until the callee's incoming ABI is independently proved.

The completed source/compiler controls retain 328/328 game TUs with zero errors
and the same 1,477 recorded warnings. The 339-file game equivalence check admits
producer metadata only. Both SAPP projections change exactly the two proved
bodies; their headers and signatures stay byte-identical. The raw reference is
5/26 TUs (68 errors/46 warnings), the storage view is 7/26 (41/64), and the
resumable-breakpoint projection is 18/26 (19/64). Per-address compiler and
readability controls pass, with one explicitly recorded carrier-extent
diagnostic transition and no suppressed debt. The public suite passes 396
tests, including an executable shared-byte/guard-word fixture.
The confirming return analysis proposes zero changes. Snapshot verification
retains Program fingerprint
`c4cb73b9e7eb4f9456c4aaa2f2a5d83740c050050ae22cc5bb2332da0f8b5c14`;
no new packed Program is published for this projection-only step.

Remaining Q-066 return/output, callable and lifetime obligations are separate.
Fixing this storage error is not evidence that the library ABI is accepted or
that the executable can already be linked or run.
