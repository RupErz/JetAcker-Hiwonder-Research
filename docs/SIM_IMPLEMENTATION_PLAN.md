# Implementation plan: baseline global-localization simulation

Companion to `docs/SIM_BASELINE_BRIEF.md`. The simulator is implemented under `sim/`.
Written 2026-11-15, revised the same day with the user's decisions (section 6; they override the brief where they differ). **Status: implemented, with the policy, odometry and global-init corrections below.**
Anything not checked against a primary source is marked **UNVERIFIED**.

Sources actually read:
- Nav2 Humble `nav2_amcl` files, fetched from `raw.githubusercontent.com/ros-navigation/navigation2/humble/nav2_amcl/` and saved in the session scratchpad:
  `src/motion_model/differential_motion_model.cpp`, `src/sensors/laser/likelihood_field_model.cpp`, `src/sensors/laser/laser.cpp`,
  `src/pf/pf.c`, `src/pf/pf_kdtree.c` (bin sizes only), `src/amcl_node.cpp`.
- `logs/amcl_params.txt`, `logs/scan_once.txt`, `maps/map_big.{yaml,pgm}`.
- `~/Documents/Project/jetacker-study` (note: NOT `~/jetacker-study`; the folder is under `Documents/Project/`).

---

## 1. Findings that change the brief

### 1.1 AMCL values (`logs/amcl_params.txt`) — all values the brief asks for are present
| Param | Value | Param | Value |
|---|---|---|---|
| alpha1..alpha5 | 0.2 each (alpha5 is not used by the differential model) | z_hit | 0.5 |
| laser_model_type | `likelihood_field` | z_rand | 0.5 |
| laser_likelihood_max_dist | 2.0 | sigma_hit | 0.2 |
| max_beams | 60 | update_min_d / update_min_a | 0.25 / 0.2 |
| min_particles / max_particles | 500 / 3000 | resample_interval | 1 |
| recovery_alpha_slow / fast | 0.0 / 0.0 | pf_err / pf_z | 0.05 / 0.99 |
| laser_max_range / laser_min_range | 10.0 / 0.2 | do_beamskip | false |
| robot_model_type | `DifferentialMotionModel` | z_max, z_short, lambda_short | 0.05, 0.05, 0.1 (unused by likelihood_field) |

Also: `set_initial_pose: True`, initial pose (0,0,0). The file is a `grep -n` dump and cuts off at `amcl_rclcpp_node:`; nothing else is missing.
`laser_max_range 10` makes AMCL's effective `range_max` = min(12, 10) = **10 m**, not the 12 m the brief says for the filter.

### 1.2 Real scan (`logs/scan_once.txt`) — checked with a script
- 1080 beams; `angle_min` −3.1241 rad (−179.0°), `angle_max` 3.1416 rad (180°), increment 0.005807 rad (0.3327°); range_min 0.15, range_max 12.0; frame `lidar_frame`.
- **Valid (finite) beams: 525 of 1080 (48.6%).** In `lidar_frame` angles they sit in two arcs: **−179.0° … −91.8°** (idx 0–262) and **+91.8° … +179.7°** (idx 814–1078).
- **`.inf` beams: 555.** One solid block, idx 263–813, **−91.5° … +91.5°** (551 beams), plus 4 isolated infs at −122.8°, −106.5°, −95.8° and 180.0°. Intensity is exactly 0.0 on the same beams.
- **No readings ≤ range_min and no zeros in `ranges`.** The shortest reading is 0.465 m at +91.8°; the 0.465 → 1.14 m run is smooth, so it is a wall seen from the side, not the robot body. There are no "very short" body hits in this scan. Range of valid readings: 0.465–1.884 m (the robot was in a small space; this one scan does not show 12 m returns).
- **The valid half is the back half of `lidar_frame`** (centred on ±180°), the opposite of the brief's "front 180°". The study snapshot explains it:
  - `jetacker-study/ros2_ws/src/simulations/jetacker_description/urdf/lidar_a1.urdf.xacro`: `lidar_frame` is the child of `lidar_link` with `rpy="0 0 π"`.
  - `.../urdf/jetacker.urdf.xacro`: `lidar_joint` puts `lidar_link` at `xyz="0.10414 0.000685 0.13378"`, `rpy="0 0 0"` from `base_link`.
  - So bearing in the robot frame = `lidar_frame` angle + π, and the valid arc becomes **|φ| ≤ ~88°, i.e. the robot's FRONT ~175°**. This matches the brief's expectation.
  - **UNVERIFIED:** this URDF is from the simulation description package in the snapshot; the live robot's TF (`ros2 run tf2_ros tf2_echo base_footprint lidar_frame`) was not available. Also unknown: where `base_link`/`base_footprint` sits relative to the rear axle.
  - The lidar is **0.104 m ahead of `base_link`**, not at the robot centre as the brief assumes (update assumption 4).
- AMCL beam pick on this scan: `step = (1080−1)/(60−1) = 18` (integer division) → beam indices 0, 18, …, 1062 (60 beams). Beams 1063–1079 are never used. **29 of the 60 are finite** here; the other 31 are `inf` (≥ range_max) and are skipped.

### 1.3 Map: the "unknown" cells are a trap
`maps/map_big.pgm` has three pixel values: 0 (occupied, 2401 cells), 254 (free, 14,691), **205 (unknown, 26,553)**. With the yaml's `negate 0`, `free_thresh 0.25`, `occupied_thresh 0.65`, Nav2's map_server computes occupancy = (255 − pixel)/255. For 205 that is 0.196, which is **< 0.25, so Nav2 would load unknown cells as FREE (value 0)**. Then AMCL's `occ_state == -1` check (`amcl_node.cpp` map conversion) treats them as free and global init would drop ~64% of the particles into unknown space outside the apartment.
- E1 has three modes. `free` is the robot baseline and also drives E2 and E3. The existing YAML maps 205 to free in this filter, so particles may initialize there.
- `unknown_unknown` represents Nav2 with correct map loading. Only pixel 254 seeds global initialization. All black occupied cells (pixel 0) seed the distance field. Gray (205) is neither free nor occupied for the filter. There is no boundary-only seeding or footprint check. All apartment filters share a separate truth map. Pixel 254 alone is floor. Pixel 205 and black block motion. Lidar stops only at black cells and the modeled door in E3. Each true center is validated at the start and after every simulation step.
- `wall_fix` is the modified filter. Gray is solid in the filter and unavailable for global initialization. The filter scores against occupied boundaries and checks particle footprints. The original wall rows are invalid because the sensor model scored deep solid interiors as perfect wall hits. All E1 modes use the same saved starts.
- The free area has 113 connected components; the main one is 14,328 cells (~35.8 m²), the next is 78. Start spots must come from the main component only.

### 1.4 Steering limit (`~/jetacker-study`)
Found, but there are several numbers and I could not tell which one the robot's test used:
- `ros2_ws/src/driver/controller/controller/ackermann.py`, `AckermannChassis.set_velocity`: `theta = atan(wheelbase*angular/linear)`, **clamped to ±37°** (`math.radians(37)`); servo mapping `500 + 1000*deg/240`. This is the hardware-side limit → **R_min = 0.216 / tan 37° = 0.287 m**.
- `odom_publisher_node.py`: `AckermannChassis(wheelbase=0.216, track_width=0.195, wheel_diameter=0.097)` (wheelbase 0.216 confirmed; `ackermann.py` defaults say 0.213). `app_cmd_vel_callback` clamps `linear.x` to ±0.2 m/s and `angular.z` to ±0.5; `acker_cmd_vel_callback` treats `angular.z` as a steering angle in radians (`R = 0.213/tan(angular.z)`), so ±0.5 rad = 28.6° → R_min = 0.396 m on that path.
- App scripts use other clamps: `app/lidar_controller.py` ±0.316 rad (18.1°, R = 0.66 m), `line_following.py`/`object_tracking.py` ±36° (`150/1000*240`).
- **Decision (confirmed by the user):** `MAX_STEER = 37°`, R_min 0.287 m, kept as a config value. ASSUMPTIONS notes that 28.6° (R 0.40 m) and 18° (R 0.66 m) appear in other code paths. **UNVERIFIED:** which path the real "random left/right turns" test went through. The brief's 0.6 m fallback is not used.

---

## 2. Nav2 Humble formulas to copy (file → function, with the math)
Variables: `(x, y, θ)` pose; `angdiff(a, b)` = a − b wrapped to [−π, π] (**UNVERIFIED**: `angleutils::angle_diff` was not opened; this is the standard definition).

### 2.1 Motion model — `src/motion_model/differential_motion_model.cpp`, `DifferentialMotionModel::odometryUpdate`
Inputs: current odom pose, `delta = (dx, dy, dθ)` = odom pose change since the last filter update; `old_θ = θ_odom − dθ`.
```
trans = hypot(dx, dy)
rot1  = 0                             if trans < 0.01
        angdiff(atan2(dy, dx), old_θ) otherwise
rot2  = angdiff(dθ, rot1)
rot1n = min(|angdiff(rot1, 0)|, |angdiff(rot1, π)|)     # backward = forward for the noise
rot2n = min(|angdiff(rot2, 0)|, |angdiff(rot2, π)|)
per particle:
  rot1_hat  = angdiff(rot1,  N(0, sqrt(a1*rot1n² + a2*trans²)))
  trans_hat = trans − N(0, sqrt(a3*trans² + a4*rot1n² + a4*rot2n²))
  rot2_hat  = angdiff(rot2,  N(0, sqrt(a1*rot2n² + a2*trans²)))
  x += trans_hat * cos(θ + rot1_hat)
  y += trans_hat * sin(θ + rot1_hat)
  θ += rot1_hat + rot2_hat
```
Backward driving: `delta` points opposite to the heading, so `rot1 ≈ ±π` and `rot2 ≈ ∓π`; the `rot*n` terms fold that to ~0, so noise is the same as driving forward, and `trans_hat` stays positive, so the particle moves backward along heading + rot1_hat. alpha5 is unused.

### 2.2 Likelihood field — `src/sensors/laser/likelihood_field_model.cpp`, `LikelihoodFieldModel::sensorFunction`
```
range_max   = min(scan.range_max, laser_max_range) = 10        # amcl_node.cpp updateFilter
range_min   = max(scan.range_min, laser_min_range) = 0.2
beam range <= range_min  →  range := range_max   (so it is skipped, below)
z_rand_mult = 1 / range_max
step        = (range_count − 1) / (max_beams − 1)   (integer division, min 1)
for each particle:
  pose = laser_pose ⊕ particle_pose            # laser offset (+0.104, 0.0007) and yaw π handled via bearings
  p = 1.0
  for i = 0, step, 2*step, … < range_count:
      skip if obs_range >= range_max or NaN      # inf is also ≥ range_max → skipped
      hit = pose.xy + obs_range * (cos(pose.θ + bearing_i), sin(pose.θ + bearing_i))
      d   = occ_dist[cell(hit)]   (max_occ_dist = 2.0 if off-map; occ_dist capped at 2.0)
      pz  = z_hit * exp(−d² / (2*sigma_hit²)) + z_rand * z_rand_mult
      p  += pz³                                  # NOT a product: p = 1 + Σ pz³
  weight *= p
total = Σ weight
```
- Combining beams: **yes, it sums cubes** (`p += pz*pz*pz`; the product `p *= pz` is commented out as "ad-hoc").
- Max-range / inf / NaN beams are skipped (not counted as a miss).
- Extremes with the robot's values: a perfect beam gives pz = 0.55 → pz³ = 0.166; a beam far from any wall gives pz = 0.05 → 1.25e-4. So with ~29 usable beams, p ranges from ~1.004 (all wrong) to ~5.8 (all perfect). Weights are flat; expect slow convergence.
- `sigma_hit` has no 1/(σ√2π) normalisation (the source says so in a NOTE).
- `occ_dist` comes from `map_update_cspace` (`src/map/map_cspace.cpp`, not read). **UNVERIFIED**; plan uses `scipy.ndimage.distance_transform_edt × 0.05`, clipped to 2.0.
- Beam bearing: `bearing_i = angle_min_in_base + i*angle_increment`; AMCL rotates `angle_min` into the base frame through TF in `updateFilter` (`amcl_node.cpp`), which is where the π yaw of `lidar_frame` enters.

### 2.3 Which beams are picked
`likelihood_field_model.cpp`, `sensorFunction`: `step = (range_count − 1)/(max_beams − 1)`; loop `i += step` starting at 0, over the **whole** scan, valid or not (see 1.2: 29 of 60 usable). No random choice. `do_beamskip` is false and the likelihood-field model does not use it anyway.

### 2.4 Global init — `src/amcl_node.cpp`, `AmclNode::globalLocalizationCallback` → `pf_init_model` (`src/pf/pf.c`) with `AmclNode::uniformPoseGenerator`
- `pf_init_model` sets `sample_count = pf->max_samples` (**always max_particles = 3000, never min**), each weight = 1/max_samples.
- Each pose from `uniformPoseGenerator`: x, y uniform over **free cells only** (`occ_state == -1`; the `NEW_UNIFORM_SAMPLING` branch picks a random entry of the free-cell list, at the cell centre; the other branch rejection-samples the map bounding box and keeps continuous x/y); heading uniform in [−π, π).
  Humble's `include/nav2_amcl/amcl_node.hpp` defines `NEW_UNIFORM_SAMPLING = 1`. Use the discrete Nav2 coordinates from `MAP_WXGX` and `MAP_WYGY` (YAML origin plus index × resolution, so cell zero is centered at the YAML origin).
- Afterwards `pf_init_ = false`, so the next scan does a **sensor update with no motion update** (`amcl_node.cpp` laser callback, `!pf_init_` branch) and then resamples. The sim should do this at 0 m driven.
- Because init always uses `max_particles`, the sim sets N = `max_particles` at init: **N = 3000 (robot setting) and N = 10000 (what-if)**. 500 and 1000 are dropped.

### 2.5 Update gating — `amcl_node.cpp`, `AmclNode::shouldUpdateFilter`
`update = |dx| > update_min_d  OR  |dy| > update_min_d  OR  |dθ| > update_min_a` (**per axis, not Euclidean distance**), with `delta` measured from the odom pose at the last update. The brief says "moved ≥ 0.25 m"; the plan uses the AMCL per-axis rule.

### 2.6 Resampling — `src/pf/pf.c`, `pf_update_resample` (+ `pf_update_sensor`, `pf_resample_limit`)
- `pf_update_sensor`: if `total > 0`, `w_i /= total`, update `w_slow`/`w_fast` with `alpha_slow/fast`; else weights reset to 1/N.
- `pf_update_resample` (naive roulette, not low-variance): cumulative table `c`; for each new particle draw `r ~ U(0,1)`, take the `i` with `c[i] ≤ r < c[i+1]`, copy that pose, weight 1, normalise at the end. With probability `w_diff = max(0, 1 − w_fast/w_slow)` it would insert a random pose. Robot has `alpha_slow = alpha_fast = 0`, so `w_slow = w_fast` after the first update, `w_diff = 0`: **recovery is OFF**, as the brief says. The brief's description matches.
- Real AMCL also stops drawing early once `n > pf_resample_limit(k)` (KLD): `n = ceil((k−1)/(2·pf_err) · (1 − 2/(9(k−1)) + sqrt(2/(9(k−1)))·pf_z)³)`, clamped to [500, 3000]; k = number of non-empty bins of 0.5 m × 0.5 m × 10° (`pf_kdtree.c`: `size = {0.50, 0.50, 10°}`). **Not copied: N stays fixed after init** (decision 3). The real filter would shrink toward 500 once concentrated, so a fixed N makes the sim's filter slightly costlier per update than the robot's and changes how it thins out; listed in ASSUMPTIONS. Roulette draw, weight reset to 1 and normalisation are copied exactly.
- `resample_interval = 1` → resample after every filter update.

### 2.7 Cluster estimate — `src/pf/pf.c`, `pf_cluster_stats`; `amcl_node.cpp`, `AmclNode::getMaxWeightHyp`
- Verified in `pf_kdtree.c`: bin key = `floor(x/0.5), floor(y/0.5), floor(θ/10°)`, where θ is the particle's stored heading. `pf_kdtree_cluster` then labels connected components of non-empty bins, where neighbours are the **3×3×3 block** around a bin (`pf_kdtree_cluster_node`, 26 neighbours, diagonals included).
- **No heading wraparound:** the angle-normalising equality check in `pf_kdtree_equal` is commented out ("TODO: make this work"), so bins at −180° and +180° are not neighbours. Also, `odometryUpdate` adds to θ without wrapping it, so the stored θ drifts outside [−π, π) over time; AMCL bins that raw value. **Copy exactly:** keep particle θ unwrapped, bin the raw θ, no wrap in the neighbour search. Wrap only for the circular mean and when comparing to truth.
- Per cluster (`pf_cluster_stats`): `weight = Σ w`, `mean_xy = Σ w·xy / weight`, `mean_θ = atan2(Σ w sinθ, Σ w cosθ)`.
- `getMaxWeightHyp` publishes the mean of the cluster with the **largest weight**. This is the estimate.
- `confidence` = weight of that cluster / total weight (weights sum to 1 after resample).
- Implementation: integer bin keys per particle, `np.unique` to get the occupied bins, connected components over those bins with a 26-neighbour rule (e.g. `scipy.ndimage.label` on a bounding-box grid with a full 3×3×3 structure, no wrap), then `np.bincount` of weights per label.
- This replaces the brief's 30° best-bin simplification; the "simplification" note in the code comments is no longer needed.

---

## 3. File layout
```
sim/
  __init__.py
  config.py        # all numbers; AMCL values read from logs/amcl_params.txt; lidar numbers read from logs/scan_once.txt
  mapio.py         # load pgm+yaml → occupied and global-init free masks by mode, EDT field, world<->grid
  geom.py          # wrap_angle, angle_diff, pose composition
  raycast.py       # vectorised ray cast on the occupancy grid
  lidar.py         # simulated scan: FOV from scan_once, noise, dropouts, mount offset + yaw
  vehicle.py       # bicycle model step, circle-footprint collision, arc lookahead
  policy.py        # 1 m steering choice, 0.5 m lookahead, reverse 0.4 m, 10 m total
  odometry.py      # noisy odometry integrator (what the filter sees)
  motion_model.py  # AMCL differential motion model (2.1)
  sensor_model.py  # likelihood field (2.2, 2.3)
  amcl.py          # ParticleFilter: init_global, init_tracking, update gating, resample, estimate
  estimate.py      # AMCL cluster estimate: 0.5 m x 0.5 m x 10 deg bins, 3x3x3 connected components, heaviest cluster
  metrics.py       # errors, classification, lock-in distance
  starts.py        # 200 fixed-seed start poses (+ room label if easy)
  experiments.py   # run_one(), E0, E1 (6 configs), E2, E3
  show_map.py      # map with 0.5 m grid + axis labels in metres, for Rupert's door endpoints
  report.py        # summary.md, success_vs_distance.png, start maps, GIFs
  run_all.py       # `python -m sim.run_all`, prints total runtime
  ASSUMPTIONS.md
  tests/test_e0.py # ray-cast check, tracking check, determinism check
  results/         # runs_<exp>.csv, summary.md, figures/*.png, *.gif
```
Output location: brief says results in `sim/results/`; its `figures/` paths go under `sim/results/figures/` (confirm).

## 4. Functions
- `config.py`: `AMCL` dataclass (parsed from the log, with fallbacks to Nav2 Humble defaults written to ASSUMPTIONS), `LIDAR` (angle_min, increment, n_beams, truth range_min 0.15 / range_max 12, `valid_mask` from scan_once, mount xy = (0.104, 0.0007) from `base_link`, mount yaw = π), `FILTER_RANGE_MAX = 10` and `FILTER_RANGE_MIN = 0.2` (AMCL's `laser_max_range`/`laser_min_range`, applied only inside the filter), `N_PARTICLES` (3000 or 10000, set at init and then fixed), `WORLD` (wheelbase 0.216, `MAX_STEER` 37°, speed 0.2, step 0.05, footprint 0.15), `NOISE`, `THRESH` (0.5 m, 30°, 135°, 0.8), `BASELINE_MODE` (`free`) and the unknown-cell mode labels listed in section 1.3.
- `mapio.load_map(yaml_path, mode) -> Map` (applies YAML trinary thresholds for the baseline and the pixel masks in section 1.3 for the alternatives); `Map.world_to_grid`, `Map.grid_to_world`, `Map.occ`, `Map.free`, `Map.dist` (metres, clipped at `laser_likelihood_max_dist`), `Map.with_extra_wall(p0, p1, thickness_cells=2)` for the E3 door.
- `raycast.cast(occ, origins, angles, max_range) -> ranges` (vectorised; grid DDA or fixed sub-cell marching; returns `inf` for no hit). Used for truth lidar and for E0.1.
- `lidar.scan(map, pose, rng, view="front"|"full360") -> ranges[1080]` (ray cast, σ 0.03 m, 2% dropouts → `inf`, beams outside the real valid mask → `inf`; E2 sets all beams valid).
- `vehicle.step(pose, steer, ds)`: bicycle model, `θ += ds·tan(δ)/L`, position along the heading; `collides(map, pose)` (circle 0.15 m against the occupancy grid / EDT); `arc_free(map, pose, steer, length=0.5)`.
- `policy.DrivingPolicy.next_move(state, map, rng)`: every 1 m pick from {−δmax, 0, +δmax}; check the next 0.5 m; try the other options; if none, request 0.4 m of opposite-steer reverse. When a reverse step is blocked, cancel the reverse and retry the normal forward lookahead. If no full-lookahead move works and the preferred reverse is blocked, try a collision-free 0.05 m forward step, then the remaining reverse options. Declare `stuck` only when no forward or reverse step is collision-free. Drive 10 m total, counting both directions.
- `odometry.Odometry.step(true_delta, signed_distance, rng) -> odom_pose`: integrate each 0.05 m step. Once per 0.25 m of path length, scale the segment's integrated XY displacement by 1 + N(0, 0.03) and add N(0, 0.02 rad) to heading. Count forward and reverse toward the interval.
- `motion_model.odometry_update(particles, odom_pose, delta, alphas, rng)` (2.1; vectorised over N).
- `sensor_model.beam_indices(n, max_beams)` (2.3); `sensor_model.likelihood_field_weights(particles, ranges, bearings, map, params) -> weights` (2.2; (N × B) gather, no Python loop over particles).
- `amcl.ParticleFilter`: `init_global(map, N, rng)`, `init_tracking(pose, N, sigma, rng)`, `should_update(odom_pose)` (2.5, per-axis), `update(odom_pose, scan, rng)` (first call after `init_global` = sensor update only; later calls = motion update then sensor update, then resample every `resample_interval`), `resample(rng)` (2.6, fixed N, roulette via `searchsorted` on the cumulative sum), `estimate()`.
- `estimate.best_cluster(particles, weights)` returns `(pose, confidence, spread)` using the exact AMCL rule in 2.7 (raw unwrapped θ binned at 10°, no wrap).
- `metrics.classify(pos_err, hdg_err, confidence)`, `metrics.lock_in(checkpoint_labels)`.
- `starts.make_starts(map, n=200, seed=...)`: free cells in the main component, ≥ 0.3 m from walls, random heading; same file for every experiment.
- `experiments.run_one(map_truth, map_filter, start, n_particles, view, seed, record=False) -> rows`; `run_experiment(name, ...)` loops the 200 starts and writes the CSV (raw position/heading errors, confidence, spread at every 0.5 m, so thresholds can be changed later). Add a terminal CSV row with the actual distance, `outcome` of `stuck` or `cannot_start`, and a reason for any run that cannot start or finish.

## 5. Build order (each step has a check; do not skip ahead)
1. `config.py`, `mapio.py`: load the map, print class counts (expect 2401 / 14,691 / 26,553), main free component size, a few world↔grid round trips. Parse `scan_once.txt` into the lidar mask and print the arc summary (must reproduce section 1.2).
2. `geom.py`, `raycast.py`: **E0.1** ray-cast check (robot facing a straight wall at a known distance, reading within 1 cell = 0.05 m). Also compare against a brute-force slow cast on random poses.
3. `lidar.py`: valid mask, noise, dropouts; check the beam picks (step 18, 60 beams) and the share of finite beams.
4. `vehicle.py`, `policy.py`, `odometry.py`: drive from several starts, plot the paths; check no collisions, turning radius ≥ 0.287 m, 10 m total, reverse branch exercised, odometry error grows as set.
5. `motion_model.py`: unit checks: zero delta leaves the cloud unchanged; forward drive spreads the cloud with σ matching the formulas; a backward drive moves the cloud backward.
6. `sensor_model.py`: unit check: for a scan from a known pose, the true pose gets the highest weight among a ring of shifted poses; a time test on 3000 × 60 (target ≪ 1 s).
7. `amcl.py` + `estimate.py`: init, gating, resample, estimate. Check on a toy case.
8. `metrics.py`, `experiments.run_one`: one complete run end-to-end, check the CSV columns.
9. **E0.2** tracking (start at the true pose, 3000 particles in a small cloud, 50 runs, ≥ 95% correct for all 10 m) and **E0.3** determinism (same seed twice → identical CSV). Gate E1 at ≥95% in every selected mode. E0 uses its own seeded start set, separate from E1–E3.
10. `starts.py` (one saved set of 200 starts with ≥0.30 m clearance from the edges of walls, gray cells, and the closed door), then **E1**: N = 3000 and N = 10000, each in `free`, `unknown_unknown`, and `wall_fix` (6 configs × 200 starts). The robot baseline uses `free` with N = 3000.
11. **E2** (360° view, N = 3000, `free`). **E3** adds the two-cell-thick door from (3.0, −1.0) to (3.0, 0.0) m in the truth map. It touches the existing walls at both ends. Use N = 3000, `free`, and the same 200 starts as E1 and E2. Compare against E1 N = 3000 in `free` mode.
12. `report.py`: summary table, success curve, start maps, the two GIFs (one flip and one wrong-place failure from E1 N=3000; needs `record=True` runs for the chosen starts), `ASSUMPTIONS.md`, `run_all.py` with total runtime.

## 6. Decisions (user, 2026-11-15) and reasons — copy into `sim/ASSUMPTIONS.md`
1. **Steering ±37°, R_min 0.287 m.** From `ackermann.py` (hardware clamp). Other code paths use smaller clamps; which one the real test used is UNVERIFIED.
2. **Copy Nav2 exactly** where we can: cluster bins 0.5 m × 0.5 m × 10° (3×3×3 connected, no heading wrap, raw θ), roulette resampling, per-axis update trigger (|dx| or |dy| > 0.25 m, |dθ| > 0.2 rad), filter `laser_max_range` 10 m while the truth lidar stays 12 m, lidar 0.104 m ahead of `base_link` (yaw π, from the URDF in the study snapshot; live TF UNVERIFIED), and the first sensor update right after global init with no motion update. Reason: the goal is to measure AMCL's own behaviour, so any approximation we add would blur the result.
3. **Particles: N = 3000 (robot setting) and N = 10000 (what-if); 500 and 1000 dropped.** Reason: Nav2's global init always creates `max_particles`, so a 500 or 1000 start is not something the robot can do. **N is fixed after init** (the real filter adapts between 500 and 3000 by KLD). Listed as a deviation.
4. **Robot baseline = `free`. E1 also runs `unknown_unknown` and `wall_fix` as described in section 1.3.** Evidence:
   - The robot's `map_big.pgm` and `map_big.yaml` have the same md5 as the repo copies: pgm `67208da0995c08fdd7d2364819f2efd0`, yaml `a79da75f626e66ecca933f1651020c6f`. The user reported the robot-side values; the repo-side values were re-checked with `md5` on 2026-11-15 and match.
   - Nav2 Humble `nav2_map_server/src/map_io.cpp`, `loadMapFromFile` (lines 246–260, Trinary): `occ = negate ? shade : 1 − shade`; `occupied_thresh < occ` → OCCUPIED (100); `occ < free_thresh` → FREE (0); else UNKNOWN (−1). Pixel 205 gives occ = 0.196 < `free_thresh` 0.25 → **FREE**. Pixels 254 → FREE, 0 → OCCUPIED. (No pixel in this map lands in the 0.25–0.65 unknown band.)
   - `amcl_node.cpp` marks a cell free only when the map value is 0, so those cells are valid for global-init sampling and for the likelihood-field distance field (they are not obstacles).
   - Consequence: about 64% of free cells the filter can start in (26,553 of 41,244) are the gray unknown area. This is what the robot's AMCL does with this map, so it is the baseline. The `unknown_unknown` runs isolate the change in AMCL's sampling mask while holding truth and the scoring model fixed.
5. **E2 (360° lidar) and E3 (fake wall) use N = 3000 and `free`.** Reason: they are one-change comparisons against E1 N = 3000 in `free` mode.

Other ASSUMPTIONS to include (carried over from the brief and this plan): 205 cells in the truth world are solid in every filter mode; start spots from the main free component only; odometry noise drawn once per 0.25 m of path length; driven distance counts reversing; `occ_dist` from a Euclidean distance transform; global particle poses at the discrete free-cell coordinates used by `NEW_UNIFORM_SAMPLING`.

## 7. UNVERIFIED list
- Live robot TF `base_footprint → lidar_frame` (the URDF in the study snapshot was used), and where `base_footprint`/`base_link` sits relative to the rear axle.
- Which steering clamp (37°, 28.6°, 18°) applied during the real drive test.
- Now settled (was UNVERIFIED): the robot's map is byte-identical to the repo's (user-reported md5, repo side re-checked), and Humble's loader reads 205 as FREE, so unknown-as-free is the baseline. Still assumed: that the robot's running AMCL loaded that file at the time of the earlier tests.
- The live robot's installed binary and compile options were not checked. The Humble source header enables `NEW_UNIFORM_SAMPLING`.
- Everything is from the Humble branch as it is today on GitHub; the robot's installed Nav2 binary version was not checked.
- Now verified (was UNVERIFIED): the cluster neighbour rule (3×3×3, no heading wrap).
