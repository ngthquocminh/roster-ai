# Exact-action approval and atomic promotion (AD-10)

An approval is a one-time persisted record bound to actor, site, action, parameter hash, candidate, baseline version, consequence-summary hash, policy version and expiry. There is no stored "approved but not yet applied" state: approving revalidates everything and moves `pending` to `consumed` in the same transaction as the baseline pointer, audit and event. If that fails, the approval is still `pending`.
