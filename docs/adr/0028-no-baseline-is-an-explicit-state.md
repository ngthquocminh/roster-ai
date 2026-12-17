# "No baseline" is an explicit state (EAD-2)

A missing `site_baseline` row means the site has no baseline. A null baseline version in an approval means "expects none", so promotion checks that none exists; a non-null one must still match when it is replaced. A mismatch either way makes the approval `stale`. Readers must show "no baseline", never an empty schedule or missing data.
