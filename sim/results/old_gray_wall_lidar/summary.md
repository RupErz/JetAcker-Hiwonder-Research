> **INVALID ARCHIVE**. Truth lidar treated gray cells as solid and produced returns at white–gray edges. Motion remained confined to surveyed white floor.

# JetAcker localization simulation

Truth uses only pixel 254 as floor. Black and gray are solid for lidar and collisions in every apartment run. The robot center is checked at the start and after every 0.05 m step. The 200 E1–E3 starts match the previous list.

**Diagnostic results.** The standard 95% E0 gate failed in free and unknown_unknown. E1–E3 were rerun on request to show the corrected outcomes. The filter settings are preserved. In particular, free still loads gray as free, and unknown_unknown leaves gray unknown.

[Invalid archive and original gray-path audit](../old_gray_truth/README.md).

| Experiment | Correct at 10 m |
| --- | ---: |
| E1_3000_unknown_free | 88/200 |
| E1_3000_unknown_unknown | 94/200 |
| E1_3000_wall_fix | 196/200 |
| E1_10000_unknown_free | 95/200 |
| E1_10000_unknown_unknown | 97/200 |
| E1_10000_wall_fix | 193/200 |
| E2_full360 | 100/200 |
| E3_fake_wall | 75/200 |
| E1_3000_unknown_unknown_footprint | 133/200 |
| E1_3000_unknown_unknown_footprint_boundary | 131/200 |
| E3_unknown_unknown_footprint | 119/200 |
| E1_3000_old_wall | 1/200 (invalid sensor model) |
| E1_10000_old_wall | 0/200 (invalid sensor model) |

## Paired results at 10 m · 3,000 particles

All comparisons use the same 200 starts and seeds. E1 and E3 can produce different paths because the closed door changes truth. The two E3 runs have identical truth paths. P-values are two-sided exact McNemar tests without multiplicity adjustment.

| Comparison | Correct before | Correct after | Wrong → correct | Correct → wrong | Exact p |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 free → E1 unknown_unknown | 88 | 94 | 10 | 4 | 0.179565 |
| E1 unknown_unknown → E1 + footprint check | 94 | 133 | 39 | 0 | 3.63798e-12 |
| E1 unknown_unknown → E1 + footprint check + boundary seeds | 94 | 131 | 37 | 0 | 1.45519e-11 |
| E1 free → E3 free | 88 | 75 | 2 | 15 | 0.00234985 |
| E3 free → E3 unknown_unknown + footprint check | 75 | 119 | 44 | 0 | 1.13687e-13 |

## E0 · free · robot baseline

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 33/50 (66.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — FAIL. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E0 · unknown_unknown · Nav2 with correct map loading

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 33/50 (66.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — FAIL. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E0 · wall_fix · modified filter (boundary seeds + footprint check)

- E0.1 ray cast: expected 1.500 m, measured 1.500 m, error 0.000 m (tolerance 0.050 m) — PASS
- E0.2 tracking: 50/50 (100.0%) correct at every checkpoint (required ≥95%); 50/50 reached 10 m — PASS. Stuck: 0; could not start: 0.
- E0.3 determinism: byte-identical checkpoint CSV — PASS

## E1_3000_unknown_free · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 11 | 186 | 3 | 1 | 41 | 0 |
| 4 | 32 | 166 | 2 | 0 | 18 | 0 |
| 6 | 64 | 135 | 1 | 1 | 22 | 0 |
| 10 | 88 | 111 | 1 | 0 | 23 | 0 |

Median distance among runs that locked in: 5.5 m. Never locked in: 112/200.

## E1_3000_unknown_unknown · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 7 | 188 | 5 | 2 | 67 | 0 |
| 4 | 38 | 160 | 2 | 1 | 24 | 0 |
| 6 | 71 | 126 | 3 | 0 | 22 | 0 |
| 10 | 94 | 105 | 1 | 0 | 20 | 0 |

Median distance among runs that locked in: 4.5 m. Never locked in: 106/200.

## E1_3000_wall_fix · wall_fix · modified filter (boundary seeds + footprint check)

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 43 | 151 | 6 | 1 | 19 | 0 |
| 4 | 141 | 59 | 0 | 0 | 10 | 0 |
| 6 | 176 | 23 | 1 | 0 | 2 | 0 |
| 10 | 196 | 4 | 0 | 0 | 0 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 4/200.

## E1_10000_unknown_free · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 3 | 195 | 2 | 1 | 178 | 0 |
| 4 | 20 | 178 | 2 | 0 | 120 | 0 |
| 6 | 55 | 145 | 0 | 0 | 69 | 0 |
| 10 | 95 | 104 | 1 | 0 | 35 | 0 |

Median distance among runs that locked in: 6 m. Never locked in: 105/200.

## E1_10000_unknown_unknown · unknown_unknown · Nav2 with correct map loading

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 196 | 3 | 2 | 188 | 0 |
| 4 | 20 | 178 | 2 | 2 | 109 | 0 |
| 6 | 59 | 141 | 0 | 0 | 53 | 0 |
| 10 | 97 | 103 | 0 | 0 | 39 | 0 |

Median distance among runs that locked in: 6 m. Never locked in: 103/200.

## E1_10000_wall_fix · wall_fix · modified filter (boundary seeds + footprint check)

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 32 | 162 | 6 | 3 | 138 | 0 |
| 4 | 117 | 82 | 1 | 0 | 26 | 0 |
| 6 | 175 | 25 | 0 | 0 | 10 | 0 |
| 10 | 193 | 7 | 0 | 0 | 1 | 0 |

Median distance among runs that locked in: 4 m. Never locked in: 7/200.

## E1_3000_unknown_unknown_footprint · unknown_unknown · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 25 | 172 | 3 | 2 | 6 | 0 |
| 4 | 97 | 102 | 1 | 1 | 2 | 0 |
| 6 | 119 | 80 | 1 | 0 | 7 | 0 |
| 10 | 133 | 66 | 1 | 0 | 11 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 67/200.

## E1_3000_unknown_unknown_footprint_boundary · unknown_unknown · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 31 | 160 | 9 | 3 | 5 | 0 |
| 4 | 100 | 100 | 0 | 0 | 4 | 0 |
| 6 | 117 | 83 | 0 | 0 | 7 | 0 |
| 10 | 131 | 68 | 1 | 0 | 9 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 69/200.

## E2_full360 · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 14 | 181 | 5 | 1 | 38 | 0 |
| 4 | 53 | 144 | 3 | 1 | 21 | 0 |
| 6 | 80 | 120 | 0 | 0 | 23 | 0 |
| 10 | 100 | 100 | 0 | 0 | 17 | 0 |

Median distance among runs that locked in: 4.5 m. Never locked in: 100/200.

## E3_fake_wall · free · robot baseline

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 8 | 184 | 8 | 3 | 34 | 0 |
| 4 | 24 | 170 | 6 | 2 | 22 | 0 |
| 6 | 49 | 146 | 5 | 2 | 23 | 0 |
| 10 | 75 | 120 | 5 | 2 | 27 | 0 |

Median distance among runs that locked in: 5.5 m. Never locked in: 125/200.

## E3_unknown_unknown_footprint · unknown_unknown · proposed improvement, not Nav2

Counts out of 200 runs. Flip is a subset of wrong direction. Confident-wrong can overlap both wrong outcomes.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 21 | 168 | 11 | 6 | 12 | 0 |
| 4 | 83 | 115 | 2 | 0 | 7 | 0 |
| 6 | 101 | 98 | 1 | 0 | 10 | 0 |
| 10 | 119 | 81 | 0 | 0 | 13 | 0 |

Median distance among runs that locked in: 3.5 m. Never locked in: 81/200.

## E1 · 3,000 · old wall · invalid sensor model

Historical filter control rerun on corrected truth. Treating solid interiors as perfect wall hits still invalidates this sensor model.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 199 | 1 | 0 | 26 | 0 |
| 4 | 0 | 200 | 0 | 0 | 44 | 0 |
| 6 | 0 | 200 | 0 | 0 | 47 | 0 |
| 10 | 1 | 199 | 0 | 0 | 33 | 0 |

Median distance among runs that locked in: 9.5 m. Never locked in: 199/200.

## E1 · 10,000 · old wall · invalid sensor model

Historical filter control rerun on corrected truth. Treating solid interiors as perfect wall hits still invalidates this sensor model.

| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 200 | 0 | 0 | 123 | 0 |
| 4 | 1 | 198 | 1 | 0 | 93 | 0 |
| 6 | 0 | 198 | 2 | 0 | 95 | 0 |
| 10 | 0 | 200 | 0 | 0 | 88 | 0 |

Median distance among runs that locked in: never. Never locked in: 200/200.

## Corrected figures

The [failure endpoint table](failure_endpoints.md) and [map](figures/failure_endpoints.png) cover 112 failures at 10 m. 92 estimated and 6 true endpoints are left of x = 3.0 m.

- [Success over distance](figures/success_vs_distance.png)
- [Baseline start map](figures/start_map_E1_3000_unknown_free.png)
- [Footprint start map](figures/start_map_E1_3000_unknown_unknown_footprint.png)
- [Wrong-place GIF](figures/wrong_place.gif), start 52. Baseline position error at 10 m: 13.35 m.
- [Side-by-side replay](figures/footprint_check_comparison.gif), start 126. Largest baseline position error at 10 m among starts fixed by the footprint variant: 13.39 m → 0.12 m.
- [Figures archive](figures.zip)
