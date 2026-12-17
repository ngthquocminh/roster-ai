# Persisted event and cursor contract (AD-21)

Each persisted event has a stream ID, an increasing sequence, a type, a time, a resource version, correlation IDs and one typed activity payload. The SSE `id` is `<stream_uuid>:<sequence>`; `Last-Event-ID` must match the stream, and replay returns only later sequences. Heartbeat comments every fifteen seconds carry no ID and are not stored.
