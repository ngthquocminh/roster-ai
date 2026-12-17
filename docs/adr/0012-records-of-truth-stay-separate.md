# Records of truth stay separate (AD-12)

PostgreSQL owns product state and the append-only, unsampled business audit. Successful audit rows are unique on `(site_id, effect_key, outcome)` and other attempts on `(site_id, attempt_id)`. Logs and traces are for diagnosis only: every exported span passes an allow-list sanitizer, client trace context is discarded, and no telemetry system can authorize or block product work. Committed datasets and baselines own evaluation. Hidden model reasoning is never recorded.
