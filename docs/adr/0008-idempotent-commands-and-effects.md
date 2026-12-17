# Idempotent commands and effects (AD-8)

Every mutating HTTP command carries an idempotency key scoped to actor, site, operation and body hash, plus the expected resource version. Tool and worker effects use stable keys such as `(agent_run_id, tool_call_id)`. Database uniqueness backs both: a replay returns the original result, and the same key with a different body fails.
