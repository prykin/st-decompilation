# Documentation index

- [Repository rules](../AGENTS.md): source of truth, evidence/ABI protections.
- [Current recovery queue](recovery-task-queue.md): accepted work and remaining tasks.
- [Current handoff](../LLM_HANDOFF.md): detailed context and historical decisions.
- [Tooling maintenance](tooling.md): module boundaries, checks and resource contract.
- [Tooling roadmap](tooling-refactor-roadmap.md): measured bottlenecks and staged refactoring.
- [Post-recovery build roadmap](post-q059-build-runtime-port-roadmap.md): linker/runtime/port order.
- [Link surface](linker-surface.md): entry-rooted dependency closure and its limits.
- [Library scope](library-scope.md), [reference](library-reference.md),
  [boundary](library-boundary.md), [return trials](library-return-trial.md):
  quarantined library evidence and promotion gates.

This index does not replace domain rules or imply that quarantined library
projections are accepted application source.
