> **INVALID ARCHIVE**. These apartment results predate the fix that restricts truth to pixel-254 floor. Gray-permissive trajectories invalidate comparisons against the corrected suite.

# JetAcker localization simulation

## E0 · unknown_unknown · Nav2 with correct map loading

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E1_3000_unknown_unknown · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 7 | 189 | 4 | 1 | 74 | 0 |
| 4 | 89 | 110 | 1 | 1 | 27 | 0 |
| 6 | 142 | 58 | 0 | 0 | 15 | 0 |
| 10 | 163 | 36 | 1 | 0 | 8 | 0 |

Median distance among runs that locked in: 4.5 m. Never locked in: 37/200.

## E1_10000_unknown_unknown · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 3 | 195 | 2 | 1 | 191 | 0 |
| 4 | 54 | 146 | 0 | 0 | 100 | 0 |
| 6 | 125 | 75 | 0 | 0 | 35 | 0 |
| 10 | 166 | 34 | 0 | 0 | 9 | 0 |

Median distance among runs that locked in: 5 m. Never locked in: 34/200.
