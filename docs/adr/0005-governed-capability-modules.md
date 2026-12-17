# Governed capability modules (AD-5)

An application-owned registry decides which tools a turn gets. Each module declares typed input and output, permission, scope, risk, approval policy, budget, idempotency, errors and evaluation cases. Risk is exactly one of `inspect`, `draft`, `compute` (needs the planner's explicit run request), `consequential` (needs exact-action approval) or `prohibited` (never installed). Loading or naming a module grants nothing.
