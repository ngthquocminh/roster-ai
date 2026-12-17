# Approval, baseline and audit storage (EAD-1)

`approval_request` holds the full approval binding, with at most one `pending` per agent run. `site_baseline` is a dedicated one-row-per-site pointer, never a column on `site` and never "the latest schedule version". `audit_event` is append-only. No module other than the pointer's owner reads or writes the baseline directly.
