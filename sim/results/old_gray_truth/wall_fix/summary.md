> **INVALID ARCHIVE**. These apartment results predate the fix that restricts truth to pixel-254 floor. Gray-permissive trajectories invalidate comparisons against the corrected suite.

# JetAcker localization simulation

## E0 · Unknown as free

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E0 · Unknown as wall

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E1_3000_unknown_wall

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 43 | 151 | 6 | 1 | 19 | 0 |
| 4 | 141 | 59 | 0 | 0 | 10 | 0 |
| 6 | 176 | 23 | 1 | 0 | 2 | 0 |
| 10 | 196 | 4 | 0 | 0 | 0 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 4/200.

## E1_10000_unknown_wall

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 32 | 162 | 6 | 3 | 138 | 0 |
| 4 | 117 | 82 | 1 | 0 | 26 | 0 |
| 6 | 175 | 25 | 0 | 0 | 10 | 0 |
| 10 | 193 | 7 | 0 | 0 | 1 | 0 |

Median distance among runs that locked in: 4 m. Never locked in: 7/200.
