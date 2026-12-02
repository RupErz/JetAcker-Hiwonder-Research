"""Execute seeded trials and the three E0 checks."""

import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial
from io import StringIO
from itertools import product
from typing import Optional

import numpy as np

from .amcl import ParticleFilter
from .config import (BASELINE_MODE, DOOR_ENDPOINTS, DOOR_THICKNESS_CELLS, N_PARTICLES,
                     PARAMS, RUN_SEED, START_SEED, TRACKING_RUNS, TRACKING_SIGMA, UNKNOWN_MODE_LABELS, WORLD)
from .lidar import scan
from .mapio import load_map, load_truth_map
from .metrics import classify, errors, lock_in
from .odometry import Odometry
from .policy import DrivingPolicy
from .raycast import cast
from .starts import make_starts
from .vehicle import collides, step


@dataclass(frozen=True)
class Checkpoint:
    run_id: int
    distance_m: float
    position_error_m: Optional[float]
    heading_error_deg: Optional[float]
    confidence: Optional[float]
    particle_spread_m: Optional[float]
    outcome: str
    flip: bool
    confident_wrong: bool
    true_x: float
    true_y: float
    true_heading_rad: float
    estimate_x: Optional[float]
    estimate_y: Optional[float]
    estimate_heading_rad: Optional[float]
    reverse_distance_m: float
    reason: str = ""


def terminal_row(run_id, distance, truth, reverse_distance, outcome, reason):
    return Checkpoint(run_id, distance, None, None, None, None, outcome, False, False,
                      *truth, None, None, None, reverse_distance, reason)


@dataclass(frozen=True)
class Frame:
    distance: float
    truth: np.ndarray
    estimate: np.ndarray
    particles: np.ndarray


def require_truth_floor(world, pose, run_id, distance):
    cell = world.world_to_grid(pose[:2])
    x, y = cell
    if not world.contains(cell) or not world.true_free[y, x] or world.occ[y, x]:
        raise RuntimeError(
            f"True pose for run {run_id} at {distance:g} m is outside traversable floor: "
            f"map ({pose[0]:.4f}, {pose[1]:.4f}), cell ({x}, {y})"
        )


def run_one(map_truth, map_filter, start, n_particles, view, seed, record=False,
            *, tracking=False, run_id=0):
    """Return checkpoint rows, plus frames when record=True."""
    policy_rng, odom_rng, lidar_rng, filter_rng = [
        np.random.default_rng(child) for child in np.random.SeedSequence(seed).spawn(4)
    ]
    truth = np.asarray(start, dtype=float).copy()
    require_truth_floor(map_truth, truth, run_id, 0)
    reason = ""
    if collides(map_truth, truth):
        reason = "start footprint in collision"
    elif not tracking and not map_filter.free.any():
        reason = "filter map has no free cells for global initialization"
    if reason:
        rows = [terminal_row(run_id, 0.0, truth, 0.0, "cannot_start", reason)]
        return (rows, []) if record else rows

    odom = Odometry()
    policy = DrivingPolicy()
    pf = ParticleFilter(map_filter)
    if tracking:
        pf.init_tracking(truth, n_particles, TRACKING_SIGMA, filter_rng)
    else:
        pf.init_global(n_particles, filter_rng)

    rows, frames = [], []
    total_steps = round(WORLD.drive_length / WORLD.step)
    stride = round(WORLD.checkpoint / WORLD.step)
    reverse_steps = 0
    for moves in range(total_steps + 1):
        if pf.should_update(odom.pose):
            pf.update(odom.pose, scan(map_truth, truth, lidar_rng, view), filter_rng)
            estimate, confidence, spread = pf.estimate()
        if moves % stride == 0:
            distance = moves * WORLD.step
            pos_error, heading_error = errors(estimate, truth)
            rows.append(Checkpoint(
                run_id, distance, pos_error, heading_error, confidence, spread,
                *classify(pos_error, heading_error, confidence),
                *truth, *estimate, reverse_steps * WORLD.step,
            ))
            if record:
                frames.append(Frame(distance, truth.copy(), estimate.copy(), pf.particles.copy()))
        if moves == total_steps:
            break
        move = policy.next_move(truth, map_truth, policy_rng, moves)
        if move is None:
            rows.append(terminal_row(run_id, moves * WORLD.step, truth,
                                     reverse_steps * WORLD.step, "stuck",
                                     "no collision-free forward or reverse step"))
            break
        steer, ds = move
        following = step(truth, steer, ds)
        require_truth_floor(map_truth, following, run_id, (moves + 1) * WORLD.step)
        odom.step(following - truth, ds, odom_rng)
        truth = following
        reverse_steps += ds < 0
    return (rows, frames) if record else rows


def checkpoint_csv(rows):
    data = StringIO(newline="")
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(Checkpoint.__dataclass_fields__)
    writer.writerows(tuple(vars(row).values()) for row in rows)
    return data.getvalue()


def write_csv(path, rows):
    path.write_bytes(checkpoint_csv(rows).encode("utf-8"))


@dataclass(frozen=True)
class RaycastResult:
    expected: float
    measured: float
    tolerance: float

    @property
    def error(self):
        return abs(self.expected - self.measured)


def raycast_check():
    resolution = 0.05
    occ = np.zeros((80, 80), dtype=bool)
    occ[:, 40] = True  # at x = 2.00 m; ray origin x = 0.50 m
    reading = cast(occ, (0.5, 1.0), np.array([0.0]), 12.0, resolution)[0]
    return RaycastResult(1.5, float(reading), resolution)


@dataclass(frozen=True)
class E0Result:
    raycast: RaycastResult
    tracking_correct: int
    tracking_completed: int
    tracking_runs: int
    deterministic: bool
    rows: list

    @property
    def tracking_fraction(self):
        return self.tracking_correct / self.tracking_runs

    @property
    def passed(self):
        return (self.raycast.error <= self.raycast.tolerance
                and self.tracking_fraction >= 0.95 and self.deterministic)


def _tracking_trial(truth, filter_map, indexed_start):
    run_id, start = indexed_start
    return run_one(truth, filter_map, start, PARAMS.max_particles, "front", RUN_SEED + run_id,
                   tracking=True, run_id=run_id)


def run_e0(mode=BASELINE_MODE, *, jobs=1):
    ray = raycast_check()
    truth, filter_map = _maps_for_mode(mode)
    closed = truth.with_extra_wall(*DOOR_ENDPOINTS, thickness_cells=DOOR_THICKNESS_CELLS)
    starts = make_starts(truth, n=TRACKING_RUNS, seed=START_SEED + 1, closed_world=closed)
    track = partial(_tracking_trial, truth, filter_map)
    if jobs == 1:
        trials = list(map(track, enumerate(starts)))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as executor:
            trials = list(executor.map(track, enumerate(starts), chunksize=2))
    completed = correct = 0
    rows = []
    for trial in trials:
        if trial[-1].distance_m == WORLD.drive_length:
            completed += 1
            correct += all(checkpoint.outcome == "correct" for checkpoint in trial)
        rows.extend(trial)
    # Repeat the first E0 tracking trial and compare the exact CSV bytes/fields.
    replay = track((0, starts[0]))
    deterministic = checkpoint_csv(row for row in rows if row.run_id == 0) == checkpoint_csv(replay)
    return E0Result(ray, correct, completed, TRACKING_RUNS, deterministic, rows)


@dataclass(frozen=True)
class Experiment:
    name: str
    n_particles: int
    mode: str
    view: str = "front"
    door: tuple = ()
    footprint_check: bool = False
    boundary_seeds: bool = False


E1_PROPOSALS = (
    Experiment("E1_3000_unknown_unknown_footprint", 3000, "unknown_unknown", footprint_check=True),
    Experiment("E1_3000_unknown_unknown_footprint_boundary", 3000, "unknown_unknown",
               footprint_check=True, boundary_seeds=True),
)
BASELINE_NAME = "E1_3000_unknown_free"


def configurations(door=DOOR_ENDPOINTS):
    for n, mode in product(N_PARTICLES, UNKNOWN_MODE_LABELS):
        label = "unknown_free" if mode == BASELINE_MODE else mode
        yield Experiment(f"E1_{n}_{label}", n, mode)
    yield Experiment("E2_full360", N_PARTICLES[0], BASELINE_MODE, view="full360")
    yield Experiment("E3_fake_wall", N_PARTICLES[0], BASELINE_MODE, door=door)


def _maps_for_mode(mode, *, footprint_check=False, boundary_seeds=False):
    filter_map = load_map(mode=mode, footprint_check=footprint_check, boundary_seeds=boundary_seeds)
    return load_truth_map(), filter_map


def experiment_maps(experiment):
    truth, filter_map = _maps_for_mode(experiment.mode,
                                      footprint_check=experiment.footprint_check,
                                      boundary_seeds=experiment.boundary_seeds)
    if experiment.door:
        truth = truth.with_extra_wall(*experiment.door, thickness_cells=DOOR_THICKNESS_CELLS)
    return truth, filter_map


def suite_starts(door):
    truth = load_truth_map()
    closed_world = truth.with_extra_wall(*door, thickness_cells=DOOR_THICKNESS_CELLS)
    return make_starts(truth, closed_world=closed_world)


def _run_start(truth, filter_map, experiment, indexed_start):
    run_id, start = indexed_start
    return run_one(truth, filter_map, start, experiment.n_particles, experiment.view,
                   RUN_SEED + run_id, run_id=run_id)


def run_experiment(experiment, starts, output, *, jobs=1):
    truth, filter_map = experiment_maps(experiment)
    run_start = partial(_run_start, truth, filter_map, experiment)
    if jobs == 1:
        trials = list(map(run_start, enumerate(starts)))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as executor:
            trials = list(executor.map(run_start, enumerate(starts), chunksize=4))
    write_csv(output / f"runs_{experiment.name}.csv", (row for trial in trials for row in trial))
    with (output / f"lock_in_{experiment.name}.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("run_id", "distance_to_lock_in_m"))
        for run_id, trial in enumerate(trials):
            distance = (lock_in([(row.distance_m, row.outcome) for row in trial])
                        if trial[-1].distance_m == WORLD.drive_length else None)
            writer.writerow((run_id, "never" if distance is None else distance))
    return trials
