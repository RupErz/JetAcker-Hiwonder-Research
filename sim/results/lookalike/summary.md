# Look-alike localization test

[E1 free failure endpoints](failure_endpoints.md) · 25/44 estimates left of x = 3.0 m (16/44 true endpoints). [Endpoint map](figures/failure_endpoints.png).

Maps have 0.05 m cells, one-cell black walls, and white traversable interiors. Dimensions are clear inside dimensions. The rectangle doorway opens at the raster edge. Lidar rays may leave through it, while the existing simulator boundary limits robot movement. Gray outside the mirrored-room walls stays unknown.

Each map gets 50 separate E0 tracking starts with the Nav2 filter. A map needs at least 95% correct for all checkpoints and a passing ray-cast and determinism check before E1. E1 uses 3,000 particles and 200 matched starts per passing map. The second filter adds the existing footprint check against black cells. Both filters use all black cells as likelihood seeds. McNemar p-values are two-sided exact tests of paired 10 m outcomes.

Flip is a subset of wrong direction. Confident-wrong overlaps the wrong outcomes.

## 6 m × 4 m rectangle with a centered 0.90 m door gap

### E0 tracking

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

### E1 · Nav2 (unknown_unknown)

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 52 | 146 | 2 | 1 | 88 | 0 |
| 4 | 124 | 76 | 0 | 0 | 15 | 0 |
| 6 | 139 | 60 | 1 | 1 | 3 | 0 |
| 10 | 157 | 43 | 0 | 0 | 5 | 0 |

Median distance among runs that locked in: 3 m. Never locked in: 43/200.

### E1 · Footprint check (proposed)

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 70 | 130 | 0 | 0 | 85 | 0 |
| 4 | 138 | 62 | 0 | 0 | 10 | 0 |
| 6 | 147 | 53 | 0 | 0 | 6 | 0 |
| 10 | 167 | 33 | 0 | 0 | 5 | 0 |

Median distance among runs that locked in: 2.5 m. Never locked in: 33/200.

### Paired comparison at 10 m

| Complete pairs | Wrong → correct | Correct → wrong | Exact McNemar p |
| ---: | ---: | ---: | ---: |
| 200/200 | 30 | 20 | 0.202639 |

## 12 m × 1.20 m corridor with closed ends

### E0 tracking

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 43/50 (86.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — FAIL. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

E1 was skipped because this map failed the E0 gate.

## Two mirrored 4 m × 3 m rooms and a 6 m × 1.20 m hallway

### E0 tracking

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

### E1 · Nav2 (unknown_unknown)

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 23 | 173 | 4 | 4 | 48 | 0 |
| 4 | 55 | 142 | 3 | 3 | 6 | 0 |
| 6 | 73 | 126 | 1 | 1 | 11 | 0 |
| 10 | 84 | 115 | 1 | 1 | 17 | 0 |

Median distance among runs that locked in: 4 m. Never locked in: 116/200.

### E1 · Footprint check (proposed)

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 28 | 169 | 3 | 2 | 15 | 0 |
| 4 | 57 | 141 | 2 | 2 | 6 | 0 |
| 6 | 74 | 125 | 1 | 1 | 14 | 0 |
| 10 | 92 | 107 | 1 | 1 | 24 | 0 |

Median distance among runs that locked in: 4.5 m. Never locked in: 108/200.

### Paired comparison at 10 m

| Complete pairs | Wrong → correct | Correct → wrong | Exact McNemar p |
| ---: | ---: | ---: | ---: |
| 200/200 | 45 | 37 | 0.439705 |
