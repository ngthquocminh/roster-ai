# Enforced persistence roles (AD-23)

A no-login owner role owns the tables, and only the migrator can assume it. The API, worker and lease roles own nothing and cannot bypass row-level security, which is forced on every tenant table and reads the actor and site from the transaction. Session and job-queue control tables are reachable only through a short list of owner-held `SECURITY DEFINER` functions.
