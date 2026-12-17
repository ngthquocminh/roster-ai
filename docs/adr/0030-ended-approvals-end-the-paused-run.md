# Ended approvals end the paused run (EAD-5)

A rejected, expired or stale approval cancels its paused agent run in the same transaction, with `status_reason` set to `approval_rejected`, `approval_expired` or `approval_stale`. An approval returns the run to `agent_running` and finishes it through the normal `execute_turn` path; there is no second resume mechanism. A resumed turn may not suspend for another approval. If a second capability ever needs approval, decide that here first.
