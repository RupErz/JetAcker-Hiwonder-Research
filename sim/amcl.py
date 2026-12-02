"""Fixed-count AMCL filter for the baseline experiments."""

import numpy as np

from .config import LIDAR, PARAMS
from .estimate import best_cluster
from .geom import angle_diff
from .motion_model import odometry_update
from .sensor_model import likelihood_field_weights


class ParticleFilter:
    def __init__(self, world, params=PARAMS):
        self.world = world
        self.params = params
        self.last_odom = None
        self.updates = 0

    def _initialize(self, particles):
        self.particles = particles
        self.weights = np.full(len(particles), 1.0 / len(particles))
        self.last_odom = None
        self.updates = 0

    # nav2_amcl/src/amcl_node.cpp: AmclNode::globalLocalizationCallback,
    # AmclNode::uniformPoseGenerator; src/pf/pf.c: pf_init_model
    def init_global(self, n, rng):
        cells = np.argwhere(self.world.free)[:, ::-1]
        samples = cells[rng.integers(len(cells), size=n)]
        xy = self.world.grid_to_world(samples, amcl=True)
        self._initialize(np.column_stack((xy, rng.uniform(-np.pi, np.pi, n))))

    def init_tracking(self, pose, n, sigma, rng):
        self._initialize(np.asarray(pose) + rng.normal(0, sigma, (n, 3)))

    def _delta(self, odom_pose):
        delta = odom_pose - self.last_odom
        delta[2] = angle_diff(odom_pose[2], self.last_odom[2])
        return delta

    # nav2_amcl/src/amcl_node.cpp: AmclNode::shouldUpdateFilter
    def should_update(self, odom_pose):
        if self.last_odom is None:
            return True
        dx, dy, dtheta = np.abs(self._delta(odom_pose))
        return (dx > self.params.update_min_d or dy > self.params.update_min_d
                or dtheta > self.params.update_min_a)

    # nav2_amcl/src/amcl_node.cpp: AmclNode::laserReceived;
    # src/pf/pf.c: pf_update_sensor
    def update(self, odom_pose, ranges, rng):
        if not self.should_update(odom_pose):
            return False
        if self.last_odom is not None:
            odometry_update(self.particles, odom_pose, self._delta(odom_pose),
                            self.params.alphas, rng)
        self.weights *= likelihood_field_weights(
            self.particles, ranges, LIDAR.bearings, self.world, self.params
        )
        total = self.weights.sum()
        if total > 0:
            self.weights /= total
        else:
            self.weights.fill(1.0 / len(self.weights))
        self.updates += 1
        if self.updates % self.params.resample_interval == 0:
            self.resample(rng)
        self.last_odom = odom_pose.copy()
        return True

    # nav2_amcl/src/pf/pf.c: pf_update_resample (roulette, fixed N, no recovery)
    def resample(self, rng):
        cumulative = np.cumsum(self.weights)
        cumulative[-1] = 1.0
        selection = np.searchsorted(cumulative, rng.random(len(self.weights)), side="right")
        self.particles = self.particles[selection]
        self.weights.fill(1.0 / len(self.weights))

    def estimate(self):
        return best_cluster(self.particles, self.weights)
