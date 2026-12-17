# An unreadable baseline fails closed (EAD-8)

If a run was made against a baseline whose assignments cannot be read, the comparison is refused with its own reason. It is never computed against an empty baseline, which would report every worker as newly added. This refuses the comparison, not the result: the run itself is still returned.
