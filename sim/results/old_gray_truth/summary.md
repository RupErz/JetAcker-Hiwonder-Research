> **INVALID ARCHIVE**. These apartment results predate the fix that restricts truth to pixel-254 floor. Gray-permissive trajectories invalidate comparisons against the corrected suite.

# JetAcker localization simulation

All E1 modes use the same 200 starts and seeds. The `unknown_unknown` truth world matches the `free` baseline.

| E1 mode | Interpretation | Correct at 10 m with N=3,000 | Correct at 10 m with N=10,000 |
| --- | --- | ---: | ---: |
| `free` | Robot baseline | 156/200 | 162/200 |
| `unknown_unknown` | Nav2 with correct map loading | 163/200 | 166/200 |
| `wall_fix` | Modified filter with boundary seeds + footprint check (differs from Nav2) | 196/200 | 193/200 |
| `unknown_unknown` + footprint check | Proposed improvement, not Nav2 | 196/200 | — |
| `unknown_unknown` + footprint check + boundary-only seeds | Proposed improvement, not Nav2 | 198/200 | — |
| `old wall` | Invalid (sensor model breaks) | 1/200 (invalid) | 0/200 (invalid) |

## Paired E1 comparisons at 10 m · 3,000 particles

Each comparison matches the same 200 start IDs and truth trajectories. The p-values use two-sided exact McNemar tests on discordant pairs, without a multiple-comparison adjustment.

| From → to | Wrong → correct | Correct → wrong | McNemar p-value |
| --- | ---: | ---: | ---: |
| free → unknown_unknown | 10 | 3 | 0.0922852 |
| unknown_unknown → footprint check | 34 | 1 | 2.09548e-09 |
| unknown_unknown → footprint check + boundary-only seeds | 35 | 0 | 5.82077e-11 |

## Paired E3 comparisons at 10 m · 3,000 particles

All 200 pairs use the same starts and seeds. Closing the door can change the driving trajectory. The two E3 runs have identical truth trajectories. P-values are two-sided exact McNemar tests without a multiple-comparison adjustment.

| From → to | Correct before | Correct after | Wrong → correct | Correct → wrong | McNemar p-value |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 free → E3 free (closed door) | 156/200 | 140/200 | 2 | 18 | 0.000402451 |
| E3 free → E3 unknown_unknown + footprint check | 140/200 | 192/200 | 54 | 2 | 4.43257e-14 |

## E0 · free · Robot baseline

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E0 · unknown_unknown · Nav2 with correct map loading

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E0 · wall_fix · Modified filter

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E1 · 3,000 · free · Robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 12 | 184 | 4 | 2 | 69 | 0 |
| 4 | 67 | 132 | 1 | 0 | 35 | 0 |
| 6 | 117 | 83 | 0 | 0 | 19 | 0 |
| 10 | 156 | 43 | 1 | 0 | 11 | 0 |

Median distance among runs that locked in: 4.75 m. Never locked in: 44/200.

## E1 · 10,000 · free · Robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 196 | 3 | 0 | 188 | 0 |
| 4 | 42 | 156 | 2 | 1 | 117 | 0 |
| 6 | 110 | 89 | 1 | 0 | 47 | 0 |
| 10 | 162 | 37 | 1 | 0 | 11 | 0 |

Median distance among runs that locked in: 5.5 m. Never locked in: 38/200.

## E1 · 3,000 · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 7 | 189 | 4 | 1 | 74 | 0 |
| 4 | 89 | 110 | 1 | 1 | 27 | 0 |
| 6 | 142 | 58 | 0 | 0 | 15 | 0 |
| 10 | 163 | 36 | 1 | 0 | 8 | 0 |

Median distance among runs that locked in: 4.5 m. Never locked in: 37/200.

## E1 · 10,000 · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 3 | 195 | 2 | 1 | 191 | 0 |
| 4 | 54 | 146 | 0 | 0 | 100 | 0 |
| 6 | 125 | 75 | 0 | 0 | 35 | 0 |
| 10 | 166 | 34 | 0 | 0 | 9 | 0 |

Median distance among runs that locked in: 5 m. Never locked in: 34/200.

## E1 · 3,000 · wall_fix · Modified filter with boundary seeds + footprint check (differs from Nav2)

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 43 | 151 | 6 | 1 | 19 | 0 |
| 4 | 141 | 59 | 0 | 0 | 10 | 0 |
| 6 | 176 | 23 | 1 | 0 | 2 | 0 |
| 10 | 196 | 4 | 0 | 0 | 0 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 4/200.

## E1 · 10,000 · wall_fix · Modified filter with boundary seeds + footprint check (differs from Nav2)

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 32 | 162 | 6 | 3 | 138 | 0 |
| 4 | 117 | 82 | 1 | 0 | 26 | 0 |
| 6 | 175 | 25 | 0 | 0 | 10 | 0 |
| 10 | 193 | 7 | 0 | 0 | 1 | 0 |

Median distance among runs that locked in: 4 m. Never locked in: 7/200.

## E1 · 3,000 · unknown_unknown + footprint check · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 57 | 137 | 6 | 2 | 11 | 0 |
| 4 | 163 | 37 | 0 | 0 | 5 | 0 |
| 6 | 187 | 13 | 0 | 0 | 5 | 0 |
| 10 | 196 | 4 | 0 | 0 | 1 | 0 |

Median distance among runs that locked in: 3 m. Never locked in: 4/200.


## E1 · 3,000 · unknown_unknown + footprint check + boundary-only seeds · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 63 | 131 | 6 | 3 | 14 | 0 |
| 4 | 162 | 37 | 1 | 1 | 4 | 0 |
| 6 | 191 | 8 | 1 | 0 | 0 | 0 |
| 10 | 198 | 2 | 0 | 0 | 1 | 0 |

Median distance among runs that locked in: 3 m. Never locked in: 2/200.

## E1 · 3,000 · old wall · Invalid (sensor model breaks)

> Invalid historical run. The sensor model scored solid interiors as perfect lidar hits.

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 199 | 1 | 0 | 26 | 0 |
| 4 | 0 | 200 | 0 | 0 | 44 | 0 |
| 6 | 0 | 200 | 0 | 0 | 47 | 0 |
| 10 | 1 | 199 | 0 | 0 | 33 | 0 |

Median distance among runs that locked in: 9.5 m. Never locked in: 199/200.

## E1 · 10,000 · old wall · Invalid (sensor model breaks)

> Invalid historical run. The sensor model scored solid interiors as perfect lidar hits.

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 200 | 0 | 0 | 123 | 0 |
| 4 | 1 | 198 | 1 | 0 | 93 | 0 |
| 6 | 0 | 198 | 2 | 0 | 95 | 0 |
| 10 | 0 | 200 | 0 | 0 | 88 | 0 |

Median distance among runs that locked in: never. Never locked in: 200/200.

## E2_full360 · free · Robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 24 | 174 | 2 | 0 | 57 | 0 |
| 4 | 106 | 92 | 2 | 1 | 21 | 0 |
| 6 | 143 | 57 | 0 | 0 | 13 | 0 |
| 10 | 161 | 39 | 0 | 0 | 12 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 39/200.

## E3_fake_wall · free · Robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 10 | 184 | 6 | 3 | 67 | 0 |
| 4 | 62 | 133 | 5 | 3 | 34 | 0 |
| 6 | 105 | 94 | 1 | 1 | 15 | 0 |
| 10 | 140 | 54 | 6 | 2 | 13 | 0 |

Median distance among runs that locked in: 5 m. Never locked in: 60/200.

## E3_unknown_unknown_footprint · unknown_unknown · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 50 | 137 | 13 | 6 | 14 | 0 |
| 4 | 143 | 54 | 3 | 1 | 10 | 0 |
| 6 | 173 | 24 | 3 | 0 | 6 | 0 |
| 10 | 192 | 7 | 1 | 0 | 5 | 0 |

Median distance among runs that locked in: 3 m. Never locked in: 8/200.

## Final figures

The success plot uses five rows at 3,000 particles. E3 on the plot is the original free-mode closed-door run.

- [Success vs. distance](figures/success_vs_distance.png)
- [Baseline start map](figures/start_map_E1_3000_unknown_free.png)
- [Footprint-check start map](figures/start_map_E1_3000_unknown_unknown_footprint.png)
- [Wrong-place failure](figures/wrong_place.gif), start 23. The free baseline was 13.35 m off at 10 m.
- [Side-by-side filter replay](figures/footprint_check_comparison.gif), start 126. This start had the largest free-baseline position error at 10 m among starts that were wrong in free mode and correct with the footprint variant. The error went from 13.40 m to 0.14 m.

### Source reports

- [unknown_unknown run](unknown_unknown/summary.md)
- [wall_fix run](wall_fix/summary.md)
- [Proposed improvement runs](proposed_improvements/summary.md)
- [Proposed closed-door run](proposed_improvements/closed_door/summary.md)
