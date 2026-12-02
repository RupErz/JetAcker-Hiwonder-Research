# Brief for coding agent: baseline global-localization simulation (JetAcker)

Repo: `~/Documents/Project/jetacker-nghiavu-research` · venv: `source ~/Documents/Project/.venv/bin/activate`
Put code in `sim/`, results in `sim/results/`. Python + numpy + matplotlib (+ scipy, Pillow, PyYAML if needed). No ROS.

## Goal
Copy, in plain Python, the method Nav2 AMCL uses for **global localization** (robot dropped somewhere with no start pose,
particles spread over the whole map), give the simulated robot the JetAcker's limits, and measure over many start spots:
how often it finds the right pose, how far it must drive, and how it fails (wrong place vs wrong direction / 180° flip).
This is the BASELINE. Do not add improvements.

## Inputs
- `maps/map_big.pgm` + `maps/map_big.yaml` (apartment, 0.05 m cells, 301×145). Read `occupied_thresh`, `free_thresh`,
  `negate`, `origin`, `resolution` from the yaml. Unknown cells = treat as walls for the world and "not free" for particles.
- `logs/amcl_params.txt` — the robot's real AMCL settings. Use these values (alpha1–alpha5, laser_model_type,
  laser_likelihood_max_dist, z_hit, z_rand, sigma_hit, max_beams, update_min_d, update_min_a, resample_interval,
  min/max_particles). If a value is missing, use the Nav2 Humble default and write it down in ASSUMPTIONS.
- `logs/scan_once.txt` — one real `/scan` message from the robot. Use it to set angle_min/angle_max/angle_increment,
  range_min/range_max, and to see which angles actually return readings (the back half may be blocked or inf).
  Report what you found before building the lidar model.

## Match AMCL's math — copy it from the source, don't invent it
Read Nav2 Humble source (GitHub: ros-navigation/navigation2, branch `humble`, folder `nav2_amcl`) and copy:
- motion model: `src/motion_model/differential_motion_model.cpp` (rot1–trans–rot2 with alpha noise, including how it
  handles driving backwards)
- sensor model: `src/sensors/laser/likelihood_field_model.cpp` (how each beam's probability is computed, how beams are
  combined into one weight — check whether it sums cubes of beam probabilities — how max-range beams are skipped,
  how the max_beams subset is chosen across the scan)
- global init: the code behind `/reinitialize_global_localization` (uniform over free cells only? how many particles?)
- resampling, and how AMCL picks the published pose (best cluster)
Put the file name + function you copied from in a comment above each function. If something can't be found, say so.

## World (truth) — the "real robot"
- **Car-like motion (bicycle model):** wheelbase 0.216 m (from robot's `odom_publisher_node.py`). Max steering angle:
  find it in the Mac snapshot (`~/jetacker-study`, look for steering/servo limits in ackermann.py or the controller);
  if not found use min turning radius 0.6 m and log it as an assumption. Cannot turn in place. Speed 0.2 m/s, step 0.05 m.
- **Footprint:** circle radius 0.15 m for collision checks (robot is ~28 cm wide).
- **Driving policy** (mimics Rupert's test "drive with random left/right turns"): every 1 m pick steering from
  {full left, straight, full right}. Before each step, check the next 0.5 m of the arc is collision-free; if not, try the
  other steering options; if none work, reverse 0.4 m with opposite steering, then continue. Drive 10 m total per run.
- **Lidar truth:** ray-cast on the world grid from the true pose. Real A1 numbers: range_max 12 m, range_min from
  scan_once. Usable view = the angles that return readings in scan_once (expected ≈ front 180°). Noise: Gaussian
  σ = 0.03 m; 2% of beams randomly return no reading. Lidar mounted at robot center (offset unknown → assumption).
- **Odometry (what the filter gets):** true motion + noise: distance × (1 + N(0, 0.03)), heading change + N(0, 0.02 rad)
  per 0.25 m driven. No drift while parked (runs never park).

## Filter — the baseline (same method as AMCL)
- Map for the filter = the original map (no fake objects).
- Global init: N particles uniform over free cells, uniform heading.
- Update only when odometry has moved ≥ update_min_d or turned ≥ update_min_a (robot values 0.25 m / 0.2 rad).
- Motion update: differential model with the robot's alphas (yes, even though the truth is car-like — that is the
  robot's real config and one of the hypotheses).
- Sensor update: likelihood field (precompute distance-to-nearest-wall with scipy `distance_transform_edt`), using
  max_beams evenly spaced across the scan exactly as AMCL picks them.
- Resample as AMCL does. Random-particle recovery OFF (robot has recovery_alpha_slow/fast = 0.0).
- **Fixed particle count per run** (real AMCL adapts between 500 and 3000 with KLD sampling; we test fixed values).
- Estimate = best cluster: bin particles into 0.5 m × 0.5 m × 30° cells, take the bin with the most total weight plus
  its neighbors, weighted mean (circular mean for heading). Record `confidence` = share of total weight in that cluster.
  Note in comments this is a simplification of AMCL's kd-tree clustering.
- Vectorize with numpy. 3000 particles × 60 beams per update must take well under 1 s.

## Measurements (every 0.5 m driven, per run)
position error (m), heading error (deg, wrapped to 0–180), confidence, particle spread.
Classify at each checkpoint:
- **correct:** position error ≤ 0.5 m AND heading error ≤ 30°
  (0.5 m because on the real robot a ~0.5 m wrong start made navigation fail; 30° is a chosen threshold)
- **wrong direction:** position ≤ 0.5 m, heading > 30°; mark **flip** if heading > 135°
- **wrong place:** position > 0.5 m
- **confident-wrong:** wrong (either kind) with confidence ≥ 0.8 — the dangerous case
Per run: outcome at 2, 4, 6, 10 m (matches robot rounds); **distance to lock in** = first checkpoint after which it
stays correct until 10 m (or "never"). Save raw errors so thresholds can be changed later without rerunning.

## Start spots
200 random true poses on free cells with ≥ 0.3 m clearance from walls, random heading, fixed seed. Same 200 starts
for every experiment. Also save which room/area each start is in if easy (else just x, y).

## Experiments (run in this order)
- **E0 sanity tests** (must pass before E1; report the numbers):
  1. Ray-cast check: robot placed facing a straight wall at a known distance → simulated reading within 1 cell.
  2. Tracking check: filter started AT the true pose (like 2D Pose Estimate), 3000 particles in a small cloud → must
     stay correct for all 10 m in ≥ 95% of 50 runs. (Mirrors the robot check where tracking worked.) If it fails, it's
     a bug or the motion-model mismatch — stop and report.
  3. Same seed twice → identical results.
- **E1 baseline:** N = 500, 1000, 3000 × 200 starts.
- **E2 360° lidar diagnostic:** N = 3000, full 360° view, everything else identical. Not an improvement — it tests
  whether flips come from the robot seeing only the front half.
- **E3 fake wall (closed door):** world grid gets an extra wall segment that the filter's map does not have.
  Endpoints come from Rupert (meters, map frame). Write `sim/show_map.py` that displays the map with a 0.5 m grid and
  axis labels in meters so he can read the bedroom door's endpoints. N = 3000, same 200 starts. Compare to E1 N=3000.

## Outputs
- `results/runs_<exp>.csv` (one row per run per checkpoint) and `results/summary.md`: table per experiment —
  correct / wrong place / wrong direction / flip / confident-wrong at 2, 4, 6, 10 m, and median distance to lock in.
- `figures/success_vs_distance.png`: % correct vs distance driven, one line per experiment.
- `figures/start_map_<exp>.png`: map with each start as an arrow colored by outcome at 10 m
  (correct / wrong direction / wrong place).
- Two GIFs (particles on map, true pose, estimate): one flip failure, one wrong-place failure from E1 N=3000.
- `sim/ASSUMPTIONS.md`: every number or choice not taken from the robot — fill in from the list below plus anything
  you add.
- Command to rerun everything: `python -m sim.run_all` from the repo root. Print total runtime.

## Assumptions list (start of `sim/ASSUMPTIONS.md` — extend it)
1. Own Python re-implementation of AMCL's method, not Nav2's code; formulas copied from Nav2 Humble source.
2. 2D only: the world is the saved map (5 cm cells). Anything the lidar sees at 13–14 cm height is what's on the map.
3. World = map exactly, except in E3 (fake wall). Real rooms also have moved furniture, people, glass, mirrors.
4. Lidar: ray-cast, Gaussian noise 0.03 m, 2% dropouts, view and beam angles from one real scan; lidar at robot center.
5. Odometry noise: 3% distance, 0.02 rad per 0.25 m. Not measured on the robot.
6. No parked drift (runs never stop), no wheel slip, no pushing into walls.
7. Truth motion: bicycle model, wheelbase 0.216 m, steering limit [from code / assumed]. Filter uses AMCL's
   differential model, as on the robot.
8. Fixed particle count (real AMCL adapts 500–3000).
9. Best-cluster estimate is a simplified version of AMCL's clustering.
10. Success thresholds 0.5 m / 30°; flip > 135°; confident ≥ 0.8.
11. Driving policy is random left/right turns for 10 m, not a planned route.
12. Start spots: 200 random, ≥ 0.3 m from walls, uniform over the map's free floor (not weighted to where a robot
    would really be dropped).
