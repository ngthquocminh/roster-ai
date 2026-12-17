# PostgreSQL queue before a broker (AD-18)

Jobs are leased from PostgreSQL. A message broker would add a second place to write and a dual-write problem, so adopt one only with a transactional outbox and after measured backlog or polling cost. Reconsider a workflow engine only for branching, multi-day, cross-system workflows.
