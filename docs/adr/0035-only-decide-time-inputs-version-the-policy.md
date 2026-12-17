# Only decide-time inputs version the policy (EAD-12)

Anything read once when the approval is requested, such as the expiry duration, is stored in the approval and never affects `policy_version`. Only settings read again at decision time do, listed explicitly in `PolicyInputsV1`. The version is derived from a hash of those inputs, never typed by hand. Otherwise an unrelated config edit would invalidate pending approvals, or a real rule change would slip past them.
