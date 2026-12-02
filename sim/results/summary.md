# JetAcker localization simulation

Truth uses only pixel 254 as floor. Black and gray block motion. Lidar returns come from black cells and the modeled door in E3. Gray alone produces no return. The robot center is checked at the start and after every 0.05 m step. The 200 E1–E3 starts match the previous list.

Both free and unknown_unknown passed the 95% E0 gate before E1–E3 ran. The filter settings are preserved. Free still loads gray as free, and unknown_unknown leaves gray unknown.

[Invalid gray-wall-lidar archive](old_gray_wall_lidar/README.md) and [earlier gray-motion archive](old_gray_truth/README.md).

| Experiment | Correct at 10 m |
| --- | ---: |
| E1_3000_unknown_free | 158/200 |
| E1_3000_unknown_unknown | 163/200 |
| E1_3000_wall_fix | 192/200 |
| E1_10000_unknown_free | 165/200 |
| E1_10000_unknown_unknown | 169/200 |
| E1_10000_wall_fix | 194/200 |
| E2_full360 | 164/200 |
| E3_fake_wall | 140/200 |
| E1_3000_unknown_unknown_footprint | 192/200 |
| E1_3000_unknown_unknown_footprint_boundary | 195/200 |
| E3_unknown_unknown_footprint | 184/200 |
| E1_3000_old_wall | 1/200 (invalid sensor model) |
| E1_10000_old_wall | 2/200 (invalid sensor model) |

## Paired results at 10 m · 3,000 particles

All comparisons use the same 200 starts and seeds. E1 and E3 can produce different paths because the closed door changes truth. The two E3 runs have identical truth paths. P-values are two-sided exact McNemar tests without multiplicity adjustment.

| Comparison | Correct before | Correct after | Wrong → correct | Correct → wrong | Exact p |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 free → E1 unknown_unknown | 158 | 163 | 8 | 3 | 0.226562 |
| E1 unknown_unknown → E1 + footprint check | 163 | 192 | 30 | 1 | 2.98023e-08 |
| E1 unknown_unknown → E1 + footprint check + boundary seeds | 163 | 195 | 32 | 0 | 4.65661e-10 |
| E1 free → E3 free | 158 | 140 | 1 | 19 | 4.00543e-05 |
| E3 free → E3 unknown_unknown + footprint check | 140 | 184 | 45 | 1 | 1.33582e-12 |

## E0 · free · robot baseline

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E0 · unknown_unknown · Nav2 with correct map loading

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E0 · wall_fix · modified filter (boundary seeds + footprint check)

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E1_3000_unknown_free · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 12 | 183 | 5 | 3 | 59 | 0 |
| 4 | 68 | 131 | 1 | 0 | 25 | 0 |
| 6 | 112 | 88 | 0 | 0 | 17 | 0 |
| 10 | 158 | 41 | 1 | 0 | 10 | 0 |

Median distance among runs that locked in: 4.75 m. Never locked in: 42/200.

## E1_3000_unknown_unknown · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 8 | 188 | 4 | 1 | 71 | 0 |
| 4 | 94 | 105 | 1 | 1 | 21 | 0 |
| 6 | 142 | 58 | 0 | 0 | 11 | 0 |
| 10 | 163 | 35 | 2 | 0 | 7 | 0 |

Median distance among runs that locked in: 4 m. Never locked in: 37/200.

## E1_3000_wall_fix · wall_fix · modified filter (boundary seeds + footprint check)

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 53 | 144 | 3 | 2 | 13 | 0 |
| 4 | 142 | 58 | 0 | 0 | 6 | 0 |
| 6 | 177 | 23 | 0 | 0 | 3 | 0 |
| 10 | 192 | 8 | 0 | 0 | 1 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 8/200.

## E1_10000_unknown_free · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 196 | 3 | 0 | 182 | 0 |
| 4 | 45 | 152 | 3 | 1 | 109 | 0 |
| 6 | 112 | 86 | 2 | 0 | 43 | 0 |
| 10 | 165 | 33 | 2 | 0 | 8 | 0 |

Median distance among runs that locked in: 5.5 m. Never locked in: 35/200.

## E1_10000_unknown_unknown · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 3 | 195 | 2 | 1 | 189 | 0 |
| 4 | 57 | 143 | 0 | 0 | 97 | 0 |
| 6 | 124 | 76 | 0 | 0 | 29 | 0 |
| 10 | 169 | 31 | 0 | 0 | 3 | 0 |

Median distance among runs that locked in: 5 m. Never locked in: 31/200.

## E1_10000_wall_fix · wall_fix · modified filter (boundary seeds + footprint check)

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 33 | 161 | 6 | 3 | 137 | 0 |
| 4 | 109 | 91 | 0 | 0 | 32 | 0 |
| 6 | 173 | 27 | 0 | 0 | 12 | 0 |
| 10 | 194 | 6 | 0 | 0 | 0 | 0 |

Median distance among runs that locked in: 4 m. Never locked in: 6/200.

## E1_3000_unknown_unknown_footprint · unknown_unknown · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 56 | 138 | 6 | 2 | 11 | 0 |
| 4 | 157 | 43 | 0 | 0 | 3 | 0 |
| 6 | 182 | 18 | 0 | 0 | 3 | 0 |
| 10 | 192 | 8 | 0 | 0 | 0 | 0 |

Median distance among runs that locked in: 3 m. Never locked in: 8/200.

## E1_3000_unknown_unknown_footprint_boundary · unknown_unknown · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 62 | 130 | 8 | 4 | 16 | 0 |
| 4 | 164 | 35 | 1 | 1 | 1 | 0 |
| 6 | 188 | 10 | 2 | 0 | 0 | 0 |
| 10 | 195 | 5 | 0 | 0 | 0 | 0 |

Median distance among runs that locked in: 3 m. Never locked in: 5/200.

## E2_full360 · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 27 | 171 | 2 | 0 | 48 | 0 |
| 4 | 101 | 97 | 2 | 1 | 23 | 0 |
| 6 | 143 | 57 | 0 | 0 | 12 | 0 |
| 10 | 164 | 36 | 0 | 0 | 7 | 0 |

Median distance among runs that locked in: 4 m. Never locked in: 36/200.

## E3_fake_wall · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 10 | 183 | 7 | 4 | 57 | 0 |
| 4 | 62 | 134 | 4 | 3 | 26 | 0 |
| 6 | 102 | 96 | 2 | 1 | 16 | 0 |
| 10 | 140 | 54 | 6 | 2 | 9 | 0 |

Median distance among runs that locked in: 4.75 m. Never locked in: 60/200.

## E3_unknown_unknown_footprint · unknown_unknown · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 48 | 139 | 13 | 6 | 14 | 0 |
| 4 | 140 | 57 | 3 | 1 | 8 | 0 |
| 6 | 164 | 32 | 4 | 0 | 5 | 0 |
| 10 | 184 | 15 | 1 | 0 | 4 | 0 |

Median distance among runs that locked in: 3 m. Never locked in: 16/200.

## E1 · 3,000 · old wall · invalid sensor model

Historical filter control rerun on corrected truth. Treating solid interiors as perfect wall hits still invalidates this sensor model.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 199 | 0 | 0 | 33 | 0 |
| 4 | 2 | 198 | 0 | 0 | 56 | 0 |
| 6 | 0 | 199 | 1 | 1 | 59 | 0 |
| 10 | 1 | 198 | 1 | 0 | 48 | 0 |

Median distance among runs that locked in: 10 m. Never locked in: 199/200.

## E1 · 10,000 · old wall · invalid sensor model

Historical filter control rerun on corrected truth. Treating solid interiors as perfect wall hits still invalidates this sensor model.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 200 | 0 | 0 | 134 | 0 |
| 4 | 1 | 198 | 1 | 0 | 105 | 0 |
| 6 | 0 | 198 | 2 | 0 | 102 | 0 |
| 10 | 2 | 198 | 0 | 0 | 88 | 0 |

Median distance among runs that locked in: 8.25 m. Never locked in: 198/200.

## Corrected figures

The [failure endpoint table](failure_endpoints.md) and [map](figures/failure_endpoints.png) cover 42 failures at 10 m. 29 estimated and 4 true endpoints are left of x = 3.0 m.

- [Success over distance](figures/success_vs_distance.png)
- [Baseline start map](figures/start_map_E1_3000_unknown_free.png)
- [Footprint start map](figures/start_map_E1_3000_unknown_unknown_footprint.png)
- [Wrong-place GIF](figures/wrong_place.gif), start 23. Baseline position error at 10 m: 13.35 m.
- [Side-by-side replay](figures/footprint_check_comparison.gif), start 126. Largest baseline position error at 10 m among starts fixed by the footprint variant: 13.40 m → 0.14 m.
- [Figures archive](figures.zip)
