# Closed workflow state machines (AD-7)

`AgentRun`, `ScheduleRun` and `ApprovalRequest` each have their own closed status graph. A UI may show one combined timeline, but the stored status types are never merged, because a single run enum allows impossible approval, cancellation and candidate states. Only a feasible `solver_completed` run can reference a candidate schedule version.

- `AgentRun`: `agent_queued` → `agent_running`, `agent_cancelled`, `agent_timed_out` or `agent_failed`; `agent_running` → `approval_required`, `agent_completed`, `agent_timed_out`, `agent_cancelled` or `agent_failed`; `approval_required` → `agent_running` (decision recorded) or `agent_cancelled` (rejected, expired or stale).
- `ScheduleRun`: `solver_queued` → `solver_running`, `solver_cancelled`, `solver_timed_out` or `solver_failed`; `solver_running` → `cancellation_requested`, `solver_completed`, `solver_infeasible`, `solver_timed_out` or `solver_failed`; `cancellation_requested` → any terminal state.
- `ApprovalRequest`: `pending` → `consumed` (approve and promote atomically), `rejected`, `expired` or `stale`.

Limits come from application configuration, never the model: running out of wall time is `timed_out`, any other limit is `failed` with reason `budget_exhausted`, and neither retries by itself. `agent_cancelled` means a run stopped without failing; it never means a user cancelled it.
