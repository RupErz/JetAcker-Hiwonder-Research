"""Car-like truth motion and circular footprint checks."""

import math
import numpy as np

from .config import WORLD


def step(pose, steer, ds):
    x, y, heading = pose
    return np.array((x + ds * math.cos(heading), y + ds * math.sin(heading),
                     heading + ds * math.tan(steer) / WORLD.wheelbase))


def collides(world, pose):
    """Test the footprint against occupied cell squares and map bounds."""
    center = world.world_to_local(pose[:2]) / world.resolution
    radius = WORLD.footprint / world.resolution
    low = np.floor(center - radius).astype(int)
    high = np.floor(center + radius).astype(int)
    if not world.contains([low, high]).all():
        return True
    ys, xs = np.nonzero(world.occ[low[1]:high[1] + 1, low[0]:high[0] + 1])
    corners = np.column_stack((xs, ys)) + low
    gaps = np.maximum(np.maximum(corners - center, center - corners - 1), 0)
    return np.any(np.sum(gaps**2, axis=1) <= radius**2)


def arc_free(world, pose, steer, length=WORLD.lookahead):
    direction = math.copysign(1, length)
    remaining = abs(length)
    while remaining > 1e-9:
        ds = min(remaining, WORLD.step)
        # Sample the midpoint as well as the end of each truth step.
        if collides(world, step(pose, steer, direction * ds / 2)):
            return False
        pose = step(pose, steer, direction * ds)
        if collides(world, pose):
            return False
        remaining -= ds
    return True
