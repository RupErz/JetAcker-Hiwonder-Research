# Invalid apartment results

> **INVALID ARCHIVE**. These apartment results predate the fix that restricts truth to pixel-254 floor. Gray-permissive trajectories invalidate comparisons against the corrected suite.

## Historical trajectory audit

Every E1–E3 row started with 0 of 200 centers on gray cells. The audit includes each initial pose and every 0.05 m truth step. The replay was checked against the saved truth checkpoints.

| Archived experiment | Truth positions on gray |
| --- | ---: |
| E1 free, E1 unknown_unknown, both E1 proposals, and E2 | 3,330/40,200 per row (8.28%) |
| E3 free and E3 plus footprint check | 3,439/40,200 per row (8.55%) |
| Historical wall and wall_fix | 0/40,200 per row |

[Audit by run file](truth_path_audit.txt). The endpoint analysis inside the preserved look-alike results still refers to the archived apartment baseline.
