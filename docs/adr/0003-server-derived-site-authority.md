# Server-derived site authority (AD-3)

Login is OIDC authorization code with PKCE, terminated at the FastAPI backend; the browser holds only an opaque session cookie, and unsafe methods also need a same-origin check and a CSRF token. Every request, tool call, job lease, approval and evidence read re-resolves actor and site from that session and current membership, with PostgreSQL row-level security behind it. A cross-site lookup looks the same as "not found".
