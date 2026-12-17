# UX rules

The interface rules that code comments and tests cite as `UX-DRn`, plus the accessibility
floor. Numbers are kept from the original design record; gaps are rules no code cites.

| Rule | What it requires |
|---|---|
| UX-DR5 | Copy names literal states and versions. No confidence scores, human-like waiting, hidden reasoning, celebration, urgency or unsupported benefit claims. |
| UX-DR6 | The conversation timeline shows every activity in persisted order and deduplicates by event identity, never by position. |
| UX-DR8 | Every number or schedule-specific claim has its own evidence link naming group, record, field or range, and version. |
| UX-DR9 | A Draft card shows resolved entities, proposed changes, kept locks, expected versions and a consequence summary, labelled "Draft — no baseline change". Edits save a new version, Discard and Run optimization are separate controls, and an ended draft is read-only. |
| UX-DR10 | Run progress shows the run ID and its literal saved state, with no invented percentage or ETA. A recovered run keeps its ID. |
| UX-DR11 | A comparison names both versions and their differences. A missing metric says "Not computed", never zero. |
| UX-DR13 | Each final state offers only actions that can succeed. A result that cannot be promoted never shows an enabled "Approve as baseline". |
| UX-DR18 | Evidence navigation loads the exact window, then focuses and highlights exactly one target. It never falls back to another. |
| UX-DR20 | Version mismatch, missing, unauthorized and stale evidence look different. Unauthorized never reveals that a record exists. |
| UX-DR24 | No unbounded scrolling: lists are paginated or windowed with counts and a stable order. |
| UX-DR25 | Loading, empty, error, stale and reconnecting are distinct states in every workspace. |
| UX-DR27 | A route change focuses the view heading; an evidence jump focuses the target once it has loaded. Focus returns to its origin after a dialog or "Return to claim". |
| UX-DR31 | Chat, Runs and Results use a centred reading column. Scenario Data may use the full width, and only its table region scrolls sideways. |
| UX-DR32 | Hierarchy comes from borders, surfaces, headings and placement. No glows, gradients, animated avatars or pulsing, and colour is never the only signal. |
| UX-DR34 | Evidence links look like links, and only the resolved target is highlighted. Reduced motion gets an equivalent, still version. |
| UX-DR35 | Send, Run optimization and Approve as baseline look different from each other, because they carry different authority. |

Four more rules that code relies on:

- **Composer:** Enter adds a line; Ctrl+Enter or Command+Enter sends. Sending never starts a run or an approval.
- **Stale data:** when a refresh fails over cached data, Scenario Data says "Stale — last verified at" with the time.
- **Different outcomes stay different.** A refusal shows its own reason, never one generic label for several causes.
- **A solver failure** shows its own error. It is never presented as a model outage, or the other way round.

## Accessibility floor

The target is WCAG 2.2 AA for the desktop journey, checked on current Chrome and Edge on
Windows with keyboard only, at 100% and 200% zoom, with larger text spacing and reduced motion.

- Status uses text, not colour alone. Lasting state changes are announced once through a polite live region.
- Tables have a caption, scoped headers and `aria-sort`.
- Dialogs trap focus, state their purpose and return focus. The approve button's accessible name includes the consequence.
- Errors are tied to the control they affect, and a draft survives a recoverable failure.

Automated checks (axe-core, semantic assertions, Playwright) are the whole proof. Manual
screen-reader testing is out of scope while the product has no real users.
