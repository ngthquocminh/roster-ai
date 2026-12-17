# Aggregate ownership and atomic bundles (AD-22)

Identity, scenario, conversation, scheduling, workflow, governance and evidence each own their own tables, and only an application use case may write across them. What commits together is fixed, and a repository may not widen it:

- accept turn: message, agent run, event
- enqueue compute: immutable run snapshot, job, event
- complete compute: terminal run, evidence references, event, and a candidate version only if feasible
- approval requests and decisions: see [0032](0032-three-approval-transactions.md)
