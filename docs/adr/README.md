# Architecture decisions

One short file per decision: what was decided and why. The code is the source of truth for
how it works today.

Code comments cite decisions by number. `AD-7` is [`0007-…`](0007-closed-workflow-state-machines.md).
`EAD-n` numbers come from the approval workflow and map as follows:

| Cited as | File | Cited as | File |
|---|---|---|---|
| EAD-1 | [0027](0027-approval-storage-homes.md) | EAD-7 | [0031](0031-expiry-is-checked-and-reads-never-write.md) |
| EAD-2 | [0028](0028-no-baseline-is-an-explicit-state.md) | EAD-8 | [0033](0033-unreadable-baseline-fails-closed.md) |
| EAD-4 | [0029](0029-approval-pause-is-persisted.md) | EAD-10 | [0034](0034-one-decision-endpoint-and-revalidation-fork.md) |
| EAD-5 | [0030](0030-ended-approvals-end-the-paused-run.md) | EAD-12 | [0035](0035-only-decide-time-inputs-version-the-policy.md) |
| EAD-6 | [0032](0032-three-approval-transactions.md) | | |

0024 and 0025 are unused: one was deferred and the other was a finished migration. New
decisions start at 0036. When a decision changes, write a new ADR and delete the old one.
