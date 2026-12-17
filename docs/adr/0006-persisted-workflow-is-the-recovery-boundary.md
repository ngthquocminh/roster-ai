# Persisted workflow is the recovery boundary (AD-6)

Messages, agent runs, tool calls, jobs, approvals, outcomes and progress events are committed before they are acknowledged. Workers hold leases with an expiry, a heartbeat and an increasing fencing epoch, and unique effect keys make an expired worker's recomputation harmless. Cancellation is persisted and cooperative. Neither process memory nor the event stream is authoritative.
