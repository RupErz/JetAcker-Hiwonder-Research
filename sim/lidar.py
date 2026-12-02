"""Generate scans at the documented A1 mount and beam bearings."""

import numpy as np

from .config import LIDAR, NOISE
from .geom import compose
from .raycast import cast


def scan(world, pose, rng, view="front", spec=LIDAR):
    if view not in ("front", "full360"):
        raise ValueError(f"Unknown lidar view: {view}")
    visible = spec.valid_mask if view == "front" else np.ones_like(spec.valid_mask)
    mount = compose(pose, (*spec.mount_xy, 0.0))
    angles = mount[2] + spec.bearings[visible] - world.origin[2]
    obstacles = world.occ if world.lidar_occ is None else world.lidar_occ
    measured = cast(obstacles, world.world_to_local(mount[:2]), angles,
                    spec.range_max, world.resolution)
    measured += rng.normal(0, NOISE.lidar_sigma, measured.size)
    invalid = ((measured < spec.range_min) | (measured >= spec.range_max)
               | (rng.random(measured.size) < NOISE.lidar_dropout))
    measured[invalid] = np.inf
    ranges = np.full(spec.valid_mask.size, np.inf)
    ranges[visible] = measured
    return ranges
