# Immutable schedule versions and isolated drafts (AD-9)

Proposals, solver inputs and solver outputs are append-only versions, and the site baseline is a pointer to one of them. Each proposal names the scenario and baseline versions it expects; stale inputs fail closed instead of being rebased. A conversation has at most one working draft, enforced by a partial unique index. A draft ends as `rejected` or `applied`, and an ended draft refuses revise, discard and run.
