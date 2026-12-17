# Internal performance thresholds (AD-26)

Four thresholds (NFR35) each have an owner: initial scenario load and exact evidence lookup within 2 s server-side, and first run event and SSE reconnect replay within 5 s at the client. They are measured on the CI reference environment against the largest fixture. They are internal checks, never a published service objective.
