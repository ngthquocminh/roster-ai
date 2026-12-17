"""Execute and ground one already-claimed planner turn."""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
import math
from time import perf_counter
import json

from application.contracts.agent_runtime import (
    AgentMessageV1,
    AgentApprovalDecisionV1,
    AgentPartV1,
    AgentRunOutcomeV1,
    AgentTurnRequestV1,
    AgentTurnV1,
)
from application.contracts.activity import (
    ActivityItemV1,
    AgentResponseActivityV1,
    ApprovalRequestActivityV1,
    RunProgressActivityV1,
    ClarificationActivityV1,
    DraftActivityV1,
    PlannerMessageActivityV1,
    TerminalOutcomeActivityV1,
)
from application.contracts.dialogue import ResolvedClarificationV1, TerminalOutcomeV1
from application.contracts.grounding import (
    GroundedClaimV1,
    GroundedFactV1,
    GroundedProseSegmentV1,
    GroundedResponseV1,
)
from application.grounding.evidence_groups import evidence_group_for_scenario_fact_group
from application.grounding.evidence_registry import (
    TrustedRecordV1,
    trusted_records_by_handle,
    trusted_results_by_citation,
)
from application.grounding.claim_tags import restates_value_only
from application.grounding.verbalize import verbalize_record
from application.ports.claim_support import ClaimSupportChecker, ClaimSupportItemV1
from application.grounding.gate import ground_answer
from application.clarification.resolve import resolve_clarification
from application.contracts.telemetry import CorrelationV1, TelemetryRecordV1
from application.ports.agent_runtime import AgentRuntime
from application.ports.agent_runtime import AgentProviderError, AgentRuntimeError
from application.capabilities.deps import AgentDepsV1
from application.contracts.capability_manifest import IncompleteManifestError
from application.capabilities.scheduling_draft import SchedulingDraftResultV1
from application.capabilities.scheduling_draft_discard import SchedulingDraftDiscardResultV1
from application.contracts.proposal import AgentDraftDiscardV1, AgentDraftWriteV1

#: Upper bound on messages handed to a provider as prior history. Applies to
#: BOTH rehydrated activity history and an already-owned `AgentTurnV1` replayed
#: on the approval resume path -- an unbounded persisted transcript is the one
#: way this bound could otherwise be bypassed.
HISTORY_MESSAGE_BOUND = 100


def resolve_draft_citation(
    outcome: AgentRunOutcomeV1, trusted_by_id: dict[str, object]
) -> AgentRunOutcomeV1:
    """Bind the model's `draft_id` citation to a trusted capability result.

    The model never authors a proposal; it cites one. Everything downstream
    renders from `resolved_draft`, which comes from the tool-result sink, so a
    citation naming no captured result is invalid output rather than a draft.

    Extracted from `execute_turn` so the golden dataset can drive this exact
    binding instead of a copy of it -- `evals/report.py` calls it for any case
    whose run produced a draft citation.
    """
    if outcome.draft is None:
        return outcome
    trusted = trusted_by_id.get(outcome.draft.draft_id)
    if not isinstance(trusted, SchedulingDraftResultV1):
        return replace(
            outcome,
            status="failed",
            failure_reason="invalid_output",
            failure_source="agent",
        )
    return replace(
        outcome,
        resolved_draft=AgentDraftWriteV1(
            proposal=trusted.proposal,
            outcome=trusted.outcome,
            version_ordinal=trusted.version_ordinal,
            observed_working_id=trusted.observed_working_id,
            observed_resource_version=trusted.observed_resource_version,
        ),
    )


def resolve_discard(calculation_results: list[object]) -> AgentDraftDiscardV1 | None:
    """Bind the turn's one trusted discard result, if any (Story 5.11).

    The discard handler makes a second one impossible, so more than one here is a
    broken invariant rather than something to pick between.
    """
    discards = [
        result for result in calculation_results
        if isinstance(result, SchedulingDraftDiscardResultV1)
    ]
    if not discards:
        return None
    assert len(discards) == 1, "at most one scheduling_draft_discard result per turn"
    (discard,) = discards
    return AgentDraftDiscardV1(
        proposal_id=discard.proposal_id,
        observed_resource_version=discard.observed_resource_version,
        version_ordinal=discard.version_ordinal,
    )


def execute_turn(
    runtime: AgentRuntime,
    deps: AgentDepsV1,
    *,
    prompt: str,
    calculation_results: list[object],
    history: tuple[ActivityItemV1, ...] | AgentTurnV1 = (),
    approvals: tuple[AgentApprovalDecisionV1, ...] = (),
    workflow_context: AgentMessageV1 | None = None,
    claim_checker: ClaimSupportChecker | None = None,
    flag_threshold: float | None = None,
) -> AgentRunOutcomeV1:
    """Run outside a database transaction, then bind claims to raw tool results."""
    owned_history = history if isinstance(history, AgentTurnV1) else rehydrate_history(history)
    if workflow_context is not None:
        owned_history = replace(owned_history, messages=(*owned_history.messages, workflow_context))
    outcome = runtime.run_turn(
        AgentTurnRequestV1(
            prompt=prompt,
            # An already-owned `AgentTurnV1` (the approval resume path supplies the
            # persisted `pending_payload` turn) skips rehydration because it is
            # already in owned form -- but it must NOT skip the bound.
            # `rehydrate_history` caps at the last 100 activities, and a resumed
            # turn replaying an unbounded persisted transcript would be the one
            # path in the app that can hand a provider an arbitrarily long history.
            history=(
                replace(owned_history, messages=owned_history.messages[-HISTORY_MESSAGE_BOUND:])
            ),
            approvals=approvals,
        )
    )
    if outcome.status != "completed":
        # A turn that did not complete binds and applies neither a draft nor a
        # discard: nothing persists from a failed turn.
        return outcome
    # Every completed turn (answer, draft, clarification, refusal) carries its
    # discard, so finalize can apply it whatever the model finally said.
    outcome = replace(outcome, resolved_discard=resolve_discard(calculation_results))
    if outcome.clarification is not None:
        return replace(
            outcome,
            resolved_clarification=resolve_clarification(outcome.clarification, deps),
        )
    by_id = trusted_results_by_citation(calculation_results, deps.evidence_registry)
    if outcome.draft is not None:
        return resolve_draft_citation(outcome, by_id)
    if outcome.answer is None:
        return outcome
    records = trusted_records_by_handle(calculation_results)
    grounded = ground_answer(outcome.answer, deps, by_id, records)
    if claim_checker is not None:
        grounded = shadow_check_facts(
            grounded, records, claim_checker, deps, flag_threshold=flag_threshold)
    return replace(outcome, grounded_response=grounded)


def _record_for(
    records: dict[str, TrustedRecordV1], reference: object
) -> TrustedRecordV1 | None:
    record_id = getattr(reference, "record_id", None)
    group = getattr(reference, "group", None)
    if record_id is None or group is None:
        return None
    for trusted in records.values():
        if (evidence_group_for_scenario_fact_group(trusted.scenario_group)  # type: ignore[arg-type]
                == group and trusted.record.get("record_id") == record_id):
            return trusted
    return None


def shadow_check_facts(
    response: GroundedResponseV1,
    records: dict[str, TrustedRecordV1],
    checker: ClaimSupportChecker,
    deps: AgentDepsV1,
    *,
    flag_threshold: float | None = None,
) -> GroundedResponseV1:
    """G' phase 3: attach a tier-1 support probability to each fact that passed
    tier 0. With `flag_threshold` (flag mode) a fact scoring below it is marked
    `wording_flagged`; without it (shadow) nothing a planner sees changes.
    Never raises, and fails open: a checker failure flags nothing."""
    items: list[ClaimSupportItemV1] = []
    unresolved = bare = 0
    try:
        for index, segment in enumerate(response.segments):
            if not (isinstance(segment, GroundedFactV1) and segment.verdict == "supported"
                    and segment.evidence_refs):
                continue
            if restates_value_only(segment.text, segment.value):
                # Tier 0 already proved everything this text says.
                bare += 1
                continue
            # A tier-0 fact carries exactly one locator: its own record.
            trusted = _record_for(records, segment.evidence_refs[0])
            if trusted is None:
                unresolved += 1
                continue
            items.append(ClaimSupportItemV1(
                item_id=f"s{index}", claim_text=segment.text,
                evidence_text=verbalize_record(trusted.scenario_group, trusted.record),
            ))
    except Exception:  # noqa: BLE001 - shadow must never affect the turn
        return response
    if not items:
        return response
    started = perf_counter()
    try:
        result = checker.check(tuple(items))
        probabilities, skipped, error = (
            dict(result.probabilities), result.skipped + unresolved, result.error)
    except Exception:  # noqa: BLE001 - shadow must never affect the turn
        probabilities, skipped, error = {}, unresolved, "checker_exception"
    segments = tuple(
        replace(
            segment, support_probability=probabilities[f"s{index}"],
            # A non-finite score is not a pass: flag it rather than skip it.
            wording_flagged=(flag_threshold is not None
                             and not (math.isfinite(probabilities[f"s{index}"])
                                      and probabilities[f"s{index}"] >= flag_threshold)),
        )
        if f"s{index}" in probabilities else segment
        for index, segment in enumerate(response.segments)
    )
    flagged = sum(1 for segment in segments
                  if isinstance(segment, GroundedFactV1) and segment.wording_flagged)
    values = list(probabilities.values())
    if deps.telemetry is not None:
        try:
            deps.telemetry.emit(TelemetryRecordV1(
                event="grounding.tier1.completed",
                occurred_at=datetime.now(timezone.utc),
                correlation=CorrelationV1(
                    request_id=deps.request_id, site_id=deps.site_id, actor_id=deps.actor_id,
                    conversation_id=deps.conversation_id, agent_run_id=deps.agent_run_id,
                ),
                labels={
                    "tier1_outcome": error or "ok",
                    "tier1_provider": str(getattr(checker, "provider", "unknown")),
                    "tier1_checked": str(len(probabilities)),
                    "tier1_skipped": str(skipped),
                    # Probability buckets, never the fact or its record.
                    "tier1_low": str(sum(1 for p in values if p < 0.5)),
                    "tier1_mid": str(sum(1 for p in values if 0.5 <= p < 0.9)),
                    "tier1_high": str(sum(1 for p in values if p >= 0.9)),
                    "tier1_flagged": str(flagged),
                    "tier1_bare": str(bare),
                },
                duration_ms=(perf_counter() - started) * 1_000,
            ))
        except Exception:  # noqa: BLE001 - product work wins
            pass
    return replace(response, segments=segments)


def terminal_status(outcome: AgentRunOutcomeV1) -> str:
    if outcome.status == "completed":
        if any(
            value is not None
            for value in (
                outcome.grounded_response,
                outcome.clarification,
                outcome.resolved_clarification,
                outcome.refusal,
                outcome.resolved_draft,
            )
        ):
            return "agent_completed"
        return "agent_failed"
    return {
        "timed_out": "agent_timed_out",
        "failed": "agent_failed",
        "suspended": "approval_required",
    }[outcome.status]


# Agent-level failure reasons this use case can render as literal planner copy.
# `cancelled` is deliberately ABSENT: no branch in `backend/agent/` emits it, and
# Story 3.4 owns `ScheduleRun` cancellation, not `AgentRun` -- so it had no
# producer and no owner. `test_every_emittable_failure_reason_has_a_terminal_
# mapping` fails if one ever appears, forcing the reason and its branch to land
# together rather than silently rendering as `capability_error`.
_AGENT_TERMINAL_COPY: dict[str, str] = {
    "provider_error": "The provider failed before the turn completed.",
    "invalid_output": "The model returned an invalid response.",
    "budget_exhausted": "The configured agent budget was exhausted.",
}
_CAPABILITY_TERMINAL_COPY = (
    "A governed capability failed without executing an unsupported action."
)

# Bound on untrusted model copy crossing into a persisted payload. Applied to
# BOTH `detail` and `next_step`: bounding one and not the other left arbitrary
# model prose unbounded on the refusal path, which is the only path whose copy
# is model-authored at all.
# A refusal can include a concise explanation and a concrete recovery path.
# Keep a finite persistence limit for untrusted model copy, but leave enough
# room that an ordinary supported-action explanation is not cut off mid-word.
_MODEL_COPY_LIMIT = 1_000


def _bounded(text: str | None) -> str | None:
    return text if text is None else text[:_MODEL_COPY_LIMIT]


def terminal_outcome(outcome: AgentRunOutcomeV1) -> TerminalOutcomeV1 | None:
    """Map every non-answer terminal path to literal bounded planner copy."""
    if outcome.status == "completed":
        if outcome.refusal is not None:
            return TerminalOutcomeV1(
                status="completed",
                reason="refused",
                # The model's own closed-vocabulary reason is carried through so
                # the three values are observable. Without this the planner saw
                # one "Refusal" label for all three, which is exactly the
                # collapse of distinct outcomes docs/UX-RULES.md forbids, and made
                # Task 1's AD-3 argument for excluding "unauthorized" moot --
                # there is nothing to leak if nothing is rendered.
                refusal_reason=outcome.refusal.reason,
                detail=_bounded(outcome.refusal.detail) or "",
                next_step=_bounded(outcome.refusal.next_step),
            )
        if outcome.clarification is not None or outcome.resolved_clarification is not None:
            return None
        if outcome.grounded_response is not None:
            return None
        if outcome.resolved_draft is not None:
            return None
        return TerminalOutcomeV1(
            # `terminal_status()` finalises this same outcome as `agent_failed`
            # -- a completed adapter call that produced nothing usable is a
            # failure to the planner. Reporting "completed" here contradicted
            # the row written in the same transaction.
            status="failed",
            reason="invalid_output",
            detail="The turn completed without a usable response.",
            next_step="Retry the request or review Scenario Data.",
        )
    if outcome.status == "timed_out":
        return TerminalOutcomeV1(
            status="timed_out",
            reason="deadline_exceeded",
            detail="The turn timed out before it completed.",
            next_step="Retry the request or review Scenario Data.",
        )
    if outcome.status == "suspended":
        return TerminalOutcomeV1(
            status="suspended",
            reason="approval_not_grantable",
            detail="The requested action cannot be approved from this workflow.",
            next_step="Review the candidate and request approval from Results.",
        )

    # Discriminate by SOURCE, never by matching the reason string.
    # `CapabilityFailureReasonV1` is an open `str` and each module declares its
    # own codes, so a manifest code can be spelled identically to an agent-level
    # reason -- `demonstration.py` already declares `budget_exhausted` and
    # `approval_required`. A string test therefore reported "The configured
    # agent budget was exhausted" when a capability had merely hit its own
    # internal limit. `failure_source` is set by whichever layer raised.
    if outcome.failure_source == "capability":
        return TerminalOutcomeV1(
            status="failed",
            reason="capability_error",
            detail=_CAPABILITY_TERMINAL_COPY,
            next_step="Retry the request or review Scenario Data.",
        )
    reason = outcome.failure_reason or "invalid_output"
    terminal_reason = reason if reason in _AGENT_TERMINAL_COPY else "invalid_output"
    return TerminalOutcomeV1(
        status="failed",
        reason=terminal_reason,
        detail=_AGENT_TERMINAL_COPY[terminal_reason],
        next_step="Retry the request or review Scenario Data.",
    )


def failed_outcome_for_exception(exc: Exception) -> AgentRunOutcomeV1:
    """Map known request-path failures by TYPE, never by error-message text.

    `contracts/agent_runtime.py` states the rule for this exact distinction:
    "the adapter maps them by type, never by string-matching an error message."
    An earlier revision tested `"provider call failed" in str(exc)`, so renaming
    that literal in `agent/runtime.py` would have silently reclassified every
    provider outage as `invalid_output` while its test -- which built the string
    itself -- stayed green.
    """
    if isinstance(exc, IncompleteManifestError):
        return AgentRunOutcomeV1(
            status="failed", failure_reason="capability_error", failure_source="capability"
        )
    if isinstance(exc, AgentProviderError):
        return AgentRunOutcomeV1(
            status="failed", failure_reason="provider_error", failure_source="agent",
            usage=getattr(exc, "usage", None),
        )
    # An unclassified exception is no better understood than a malformed
    # output, so both land on the same honest reason.
    return AgentRunOutcomeV1(
        status="failed", failure_reason="invalid_output", failure_source="agent",
        retry_rule=getattr(exc, "retry_rule", None),
        retry_cause=getattr(exc, "retry_cause", None),
    )


def visible_response(outcome: AgentRunOutcomeV1, deps: AgentDepsV1) -> GroundedResponseV1:
    return outcome.grounded_response or GroundedResponseV1(
        scenario_version_id=deps.scenario_version_id,
        segments=(),
    )


def activity_payload(
    outcome: AgentRunOutcomeV1, deps: AgentDepsV1
) -> GroundedResponseV1 | ResolvedClarificationV1 | AgentDraftWriteV1 | TerminalOutcomeV1:
    if outcome.resolved_clarification is not None:
        return outcome.resolved_clarification
    if outcome.resolved_draft is not None:
        return outcome.resolved_draft
    terminal = terminal_outcome(outcome)
    if terminal is not None:
        return terminal
    return visible_response(outcome, deps)


def _response_visible_text(response: GroundedResponseV1) -> str:
    parts: list[str] = []
    for segment in response.segments:
        if isinstance(segment, GroundedProseSegmentV1):
            parts.append(segment.text)
        elif isinstance(segment, GroundedClaimV1) and segment.verdict == "supported":
            parts.append(f"{segment.value} {segment.unit}")
        elif isinstance(segment, GroundedClaimV1):
            parts.append(f"Claim unavailable: {segment.failure}")
        elif isinstance(segment, GroundedFactV1) and segment.verdict == "supported":
            parts.append(segment.text)
        elif isinstance(segment, GroundedFactV1):
            parts.append(f"{segment.text} (unverified: {segment.failure})")
    return " ".join(part.strip() for part in parts if part.strip())


def outcome_visible_text(outcome: AgentRunOutcomeV1) -> str:
    """Single planner-visible text projection shared by runtime and evaluation."""
    if outcome.grounded_response is not None:
        return _response_visible_text(outcome.grounded_response)
    if outcome.resolved_clarification is not None:
        return outcome.resolved_clarification.question
    if outcome.clarification is not None:
        return outcome.clarification.question
    if outcome.refusal is not None:
        return outcome.refusal.detail
    if outcome.resolved_draft is not None:
        return outcome.resolved_draft.proposal.consequence_summary
    return outcome.output_text or ""


def rehydrate_history(activities: tuple[ActivityItemV1, ...]) -> AgentTurnV1:
    """Rebuild bounded owned history from visible persisted activities only.

    Raw framework transcripts and ``AgentTurnV1`` itself remain unpersisted;
    their provenance envelope belongs to Epic 4 (AD-12).
    """
    messages: list[AgentMessageV1] = []
    for activity in activities[-HISTORY_MESSAGE_BOUND:]:
        if isinstance(activity, PlannerMessageActivityV1):
            role, text = "user", activity.text
        elif isinstance(activity, AgentResponseActivityV1):
            # A failed or timed-out turn persists a response with no segments,
            # which is truthful -- it produced no visible content. Dropping it
            # here would leave two adjacent user turns in the rehydrated
            # history, which several providers reject outright. This is
            # application-owned text standing in for a turn that produced none;
            # it is never presented as model output.
            role = "assistant"
            text = _response_visible_text(activity.response) or (
                "The previous turn did not complete."
            )
        elif isinstance(activity, ClarificationActivityV1):
            role, text = "assistant", activity.clarification.question
            # These ordered choices were rendered alongside the question. Losing
            # them makes a follow-up such as "the first worker" unresolvable.
            # Serialize labels as data, never as instructions or invented tools.
            if activity.clarification.candidates:
                text += "\nDisplayed choices (in order): " + json.dumps([
                    {'group': candidate.group, 'record_id': candidate.record_id,
                     'label': candidate.label}
                    for candidate in activity.clarification.candidates
                ], ensure_ascii=False)
            if activity.clarification.dropped_candidate_count:
                text += (f"\n{activity.clarification.dropped_candidate_count} additional "
                         "candidates were not displayed.")
        elif isinstance(activity, DraftActivityV1):
            role, text = "assistant", activity.consequence_summary
        elif isinstance(activity, ApprovalRequestActivityV1):
            role = "assistant"
            # This is a historical request, never an approval grant or a claim
            # about its current state. Only the authenticated decision path can
            # populate AgentTurnRequestV1.approvals.
            text = "Historical approval request: " + json.dumps({
                'approval_id': str(activity.approval_id),
                'state_at_event': activity.approval_state,
                'schedule_run_id': str(activity.schedule_run_id),
                'candidate_schedule_version_id': str(activity.candidate_schedule_version_id),
                'baseline_schedule_version': activity.baseline_schedule_version,
                'consequence_summary': activity.consequence_summary,
            }, ensure_ascii=False)
        elif isinstance(activity, RunProgressActivityV1):
            role = "assistant"
            text = "Historical schedule run progress: " + json.dumps({
                'schedule_run_id': str(activity.schedule_run_id),
                'status': activity.status, 'reason': activity.reason,
                'resource_version': activity.resource_version,
            })
        elif isinstance(activity, TerminalOutcomeActivityV1):
            role = "assistant"
            text = f"The previous turn did not complete: {activity.outcome.reason}."
        else:  # defensive for future ActivityItemV1 variants
            raise ValueError(f"unsupported history activity {type(activity).__name__}")
        if text:
            messages.append(
                AgentMessageV1(
                    role=role,
                    parts=(AgentPartV1(kind="text", text=text),),
                )
            )
    return AgentTurnV1(messages=tuple(messages))


__all__ = [
    "resolve_draft_citation",
    "execute_turn",
    "failed_outcome_for_exception",
    "activity_payload",
    "rehydrate_history",
    "outcome_visible_text",
    "terminal_outcome",
    "terminal_status",
    "visible_response",
]
