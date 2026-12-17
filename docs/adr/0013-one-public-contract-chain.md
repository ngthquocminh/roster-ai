# One public contract chain (AD-13)

FastAPI publishes REST commands and queries plus persisted SSE. OpenAPI generates the frontend types, and the SPA uses one typed client, so no request or response type is written by hand. Errors are RFC 7807 problem details with a stable code. Commands stay durable without SSE.
