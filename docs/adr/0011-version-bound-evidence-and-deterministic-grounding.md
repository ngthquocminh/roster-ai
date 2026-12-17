# Version-bound evidence and deterministic grounding (AD-11)

An evidence reference names the scenario version, the run or schedule version, the group, the record and optionally a field or range; it never falls back to another version or row. Application calculators produce every number: the model writes a `{{handle}}` placeholder and the gate fills in the trusted value, or tags a record fact with `<claim>` and the gate compares it with the record. A claim that fails is shown as failed, not removed. Missing, unauthorized and version-mismatched evidence stay distinct failures.

We first banned digits the model had not been given from its prose, and dropped that rule because it blocked real task names and planner-supplied values. The remaining gap is deliberate: a number typed outside a placeholder is plain, unverified prose.
