# The approval pause is persisted (EAD-4)

Requesting approval commits the binding, the run's move to `approval_required`, the agent's pending call with its resumable history, and one event before anything is acknowledged. A reload rebuilds the same pause and the same decision controls from the database alone.
