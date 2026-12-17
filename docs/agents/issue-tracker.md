# Issue tracker: GitHub, in a private repository

Specs, tickets and bugs are GitHub issues on **`ngthquocminh/roster-ai-planning`** (private),
not on this repository, which is public. Use the `gh` CLI.

**Pass `-R ngthquocminh/roster-ai-planning` to every `gh issue` and `gh label` command.** Inside this
checkout `gh` defaults to the public repository, and an issue created there is public at
once. `gh pr` commands take no `-R`: pull requests belong here.

- **Create:** `gh issue create -R ngthquocminh/roster-ai-planning --title "..." --body "..."`
- **Read:** `gh issue view <n> -R ngthquocminh/roster-ai-planning --json number,title,body,labels,comments`
- **List:** `gh issue list -R ngthquocminh/roster-ai-planning --state open --json number,title,labels`
- **Sub-issue:** add `--parent <n>` when creating.
- **Blocking:** add `--blocked-by <n>,<n>` when creating, or `gh issue edit <n> --add-blocked-by <n>`. Open blockers: `gh api repos/ngthquocminh/roster-ai-planning/issues/<n> --jq .issue_dependencies_summary.blocked_by`; 0 means it can start.
- **Comment, label, close:** `gh issue comment`, `gh issue edit --add-label` / `--remove-label`, `gh issue close`.

"Publish to the issue tracker" means create an issue there. "Fetch the ticket" means read it there.

**PRs as a request surface: no.**

## In pull requests and commits

Readers of this repository cannot open the private tickets, so a pull request must make sense
without them. Cite a ticket as `roster-ai-planning#12`, and never paste its text.

## Wayfinding operations

- **Map:** one issue labelled `wayfinder:map`.
- **Child ticket:** a sub-issue of the map, labelled `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling` or `wayfinder:task`.
- **Frontier:** the map's open sub-issues with no assignee and no open blocker, in map order: `gh api --paginate repos/ngthquocminh/roster-ai-planning/issues/<map>/sub_issues`.
- **Claim:** `gh issue edit <n> --add-assignee @me`, before any other work.
- **Resolve:** comment with the answer, close the issue, then link it under the map's `## Decisions so far`.
