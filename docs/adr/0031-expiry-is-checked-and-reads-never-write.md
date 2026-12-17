# Expiry is checked on read, and reads never write (EAD-7)

`expires_at` decides by comparison. Any read of an overdue approval shows it as expired with no decision controls, and writes nothing. The stored state changes only when someone tries to decide it. There is no expiry job, so "pending but overdue" is a presented state, not a stored one.
