"""Nav2 Humble's likelihood field model."""

import numpy as np
from scipy.ndimage import map_coordinates

from .config import LIDAR, WORLD
from .geom import compose


# nav2_amcl/src/sensors/laser/likelihood_field_model.cpp:
# LikelihoodFieldModel::sensorFunction
def beam_indices(n, max_beams):
    step = max(1, (n - 1) // (max_beams - 1))
    return np.arange(0, n, step)


# nav2_amcl/src/sensors/laser/likelihood_field_model.cpp:
# LikelihoodFieldModel::sensorFunction; src/amcl_node.cpp: AmclNode::updateFilter
def likelihood_field_weights(particles, ranges, bearings, world, params):
    range_max = min(LIDAR.range_max, params.laser_max_range)
    range_min = max(LIDAR.range_min, params.laser_min_range)
    indices = beam_indices(len(ranges), params.max_beams)
    obs = ranges[indices]
    obs = np.where(obs <= range_min, range_max, obs)
    valid = (obs < range_max) & ~np.isnan(obs)
    laser = compose(particles, (*LIDAR.mount_xy, 0.0))
    headings = laser[:, 2, None] + bearings[indices[valid]]
    endpoints = laser[:, None, :2] + obs[valid, None] * np.stack(
        (np.cos(headings), np.sin(headings)), axis=-1
    )
    # MAP_GXWX/MAP_GYWY round about the map origin cell in AMCL's grid.
    cells = np.floor(world.world_to_local(endpoints) / world.resolution + 0.5).astype(np.intp)
    on_map = world.contains(cells)
    x, y = cells[on_map].T
    distance = np.full(headings.shape, world.max_dist)
    distance[on_map] = world.dist[y, x]
    pz = params.z_hit * np.exp(-distance**2 / (2 * params.sigma_hit**2)) + params.z_rand / range_max
    weights = 1.0 + np.sum(pz**3, axis=1)
    if world.wall_clearance is not None:
        centers = world.world_to_local(particles[:, :2]) / world.resolution - 0.5
        clearance = map_coordinates(world.wall_clearance, centers.T[::-1], order=1, cval=-np.inf)
        fits = clearance >= WORLD.footprint
        # Preserve the scan likelihood if no particle fits so the next update can recover.
        if fits.any():
            weights[~fits] = 0.0
    return weights
