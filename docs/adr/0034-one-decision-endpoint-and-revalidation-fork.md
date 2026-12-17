# One decision endpoint, one revalidation fork (EAD-10)

Approve and reject share one endpoint and one revalidation step. A business mismatch ends the approval as `stale`, or `expired` if time ran out, and is never retried: candidate, baseline, hashes, policy version, or the requester no longer being an active member of the site. Only an infrastructure failure rolls back and leaves it `pending`. The person deciding is checked earlier, by the session; failing that check changes nothing.
