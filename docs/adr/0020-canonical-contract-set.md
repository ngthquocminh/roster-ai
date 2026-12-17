# Canonical contract set (AD-20)

`backend/application/contracts/` owns the versioned schemas every layer shares; adapters translate only at the edge. Hashes are SHA-256 over RFC 8785 canonical JSON. Schedule intervals are integer-minute, half-open offsets `[start_minute, end_minute)` from a UTC `horizon_start` with an IANA `site_timezone`, and only the solver adapter converts them to float hours.
