# Documentation ownership

One owner per audience prevents drift.

- **The reviewer entry point is the repository [README](../README.md)**: what the
  system is, how authority is partitioned, what the evidence shows, and what is
  still open. Everything else supports it.
- **Reviewer-facing system documentation** lives in `docs/`: the
  [walkthrough](WALKTHROUGH.md), [architecture](ARCHITECTURE.md), setup,
  configuration, and the API pointer. Diagrams referenced by the README live in
  `docs/assets/`.
- **Architecture decisions** are in [`adr/`](adr/README.md), one short file each.
  Comments cite them as `AD-n` and `EAD-n`.
- **[Interface rules](UX-RULES.md)** are cited as `UX-DRn`.
- **`docs/agents/`** configures the engineering skills: where tickets live and
  which domain docs to read.
- **Planning records** (requirements, stories, retros, tickets) are kept in a
  private repository, not here. `Story n.n`, `FR-n`, `NFR-n` and "Epic n" in
  comments refer to it; the comment itself should say what matters.
- **Superseded designs** (the v0.3/v0.4 stack and its task-level provider
  seam) were removed; they remain in git history.
