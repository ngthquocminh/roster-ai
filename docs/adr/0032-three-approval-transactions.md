# Three approval transactions (EAD-6)

Each bundle is one transaction, and any failure rolls all of it back:

- **TX1 request:** pending approval, saved agent call, `approval_required`, audit, event
- **TX2 approve:** revalidation, `consumed`, baseline pointer, audit, event, agent resume, and the promoted draft marked `applied`
- **TX3 reject, expire or stale:** ended approval, cancelled agent run with its reason, audit, event

All three share the approval ID as effect key and are told apart by outcome, so a second promotion is impossible.
