# Hexagonal module boundary (AD-1)

Domain and application code sit at the centre; HTTP, worker, agent, solver, identity, persistence and telemetry are adapters that call application ports and use cases. Domain and application code must not import FastAPI, PydanticAI, SQLAlchemy, an identity provider, Logfire or a model provider, so that no framework type becomes a product contract. `backend/tests/architecture/` enforces it.
