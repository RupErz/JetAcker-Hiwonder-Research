"""Simulator settings and parsers for the robot's captured inputs."""

from dataclasses import dataclass, fields
import math
from pathlib import Path
import re

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MAP_PATH = ROOT / "maps" / "map_big.yaml"
RESULTS = ROOT / "sim" / "results"
BASELINE_MODE = "free"
UNKNOWN_MODE_LABELS = {
    "free": "robot baseline",
    "unknown_unknown": "Nav2 with correct map loading",
    "wall_fix": "modified filter (boundary seeds + footprint check)",
}
N_PARTICLES = (3000, 10000)
DOOR_ENDPOINTS = ((3.0, -1.0), (3.0, 0.0))
DOOR_THICKNESS_CELLS = 2
START_SEED = 20261115
RUN_SEED = 731
TRACKING_SIGMA = (0.02, 0.02, math.radians(2))
TRACKING_RUNS = 50


@dataclass(frozen=True)
class AMCL:
    # Humble defaults, overridden by the recorded robot parameters.
    alpha1: float = 0.2
    alpha2: float = 0.2
    alpha3: float = 0.2
    alpha4: float = 0.2
    alpha5: float = 0.2
    laser_model_type: str = "likelihood_field"
    laser_likelihood_max_dist: float = 2.0
    laser_max_range: float = 100.0
    laser_min_range: float = -1.0
    z_hit: float = 0.5
    z_rand: float = 0.5
    sigma_hit: float = 0.2
    max_beams: int = 60
    update_min_d: float = 0.25
    update_min_a: float = 0.2
    resample_interval: int = 1
    min_particles: int = 500
    max_particles: int = 2000
    recovery_alpha_slow: float = 0.0
    recovery_alpha_fast: float = 0.0

    @classmethod
    def from_log(cls, path=ROOT / "logs" / "amcl_params.txt"):
        # grep -n prefixes every line. The first section is AMCL.
        section = path.read_text().split("amcl_map_client:", 1)[0]
        entries = dict(re.findall(r"^\d+[:-]\s+(\w+):\s*([^\n]+)$", section, re.M))
        return cls(**{
            item.name: item.type(entries[item.name].strip().strip("\"'"))
            for item in fields(cls) if item.name in entries
        })

    @property
    def alphas(self):
        return self.alpha1, self.alpha2, self.alpha3, self.alpha4, self.alpha5


@dataclass(frozen=True)
class LidarSpec:
    angle_min: float
    angle_max: float
    angle_increment: float
    range_min: float
    range_max: float
    valid_mask: np.ndarray
    mount_xy: tuple = (0.104, 0.0007)
    mount_yaw: float = math.pi

    @classmethod
    def from_log(cls, path=ROOT / "logs" / "scan_once.txt"):
        header, ranges = path.read_text().split("\nranges:\n", 1)
        angles_and_ranges = dict(re.findall(
            r"^(angle_\w+|range_\w+): ([^\n]+)$", header, re.M
        ))
        readings = np.array([
            float(line[2:].strip().lower().replace(".inf", "inf").replace(".nan", "nan"))
            for line in ranges.split("\nintensities:", 1)[0].splitlines()
            if line.startswith("- ")
        ])
        return cls(**{key: float(value) for key, value in angles_and_ranges.items()},
                   valid_mask=np.isfinite(readings))

    @property
    def bearings(self):
        return self.angle_min + np.arange(self.valid_mask.size) * self.angle_increment + self.mount_yaw


@dataclass(frozen=True)
class World:
    wheelbase: float = 0.216
    max_steer: float = math.radians(37)
    speed: float = 0.2
    step: float = 0.05
    footprint: float = 0.15
    drive_length: float = 10.0
    checkpoint: float = 0.5
    steer_interval: float = 1.0
    lookahead: float = 0.5
    reverse_length: float = 0.4
    start_clearance: float = 0.3


@dataclass(frozen=True)
class Noise:
    lidar_sigma: float = 0.03
    lidar_dropout: float = 0.02
    odom_distance: float = 0.03
    odom_heading: float = 0.02
    odom_reference_distance: float = 0.25


@dataclass(frozen=True)
class Thresholds:
    position: float = 0.5
    heading: float = 30
    flip: float = 135
    confidence: float = 0.8


PARAMS = AMCL.from_log()
LIDAR = LidarSpec.from_log()
FILTER_RANGE_MAX = min(LIDAR.range_max, PARAMS.laser_max_range)
FILTER_RANGE_MIN = max(LIDAR.range_min, PARAMS.laser_min_range)
WORLD = World()
NOISE = Noise()
THRESH = Thresholds()
