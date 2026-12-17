# Deterministic evidence for invariants, live evidence for conversation (AD-16)

Normal CI uses model doubles and versioned golden datasets and never calls a live provider; live runs are explicit and budgeted. Deterministic evidence is the authority for application invariants, and recorded live conversations are the authority for how the agent actually behaves. Neither substitutes for the other, so a missing or failing live suite blocks release. Every report binds the versions it measured. The current thresholds are in [RELEASE-GATES.md](../RELEASE-GATES.md).
