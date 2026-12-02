"""Integrate motion and apply odometry noise every quarter-metre driven."""

import math

import numpy as np

from .config import NOISE
from .geom import wrap_angle


class Odometry:
    def __init__(self):
        self.pose = np.zeros(3)
        self._segment_xy = np.zeros(2)
        self._distance_driven = 0.0

    def step(self, true_delta, signed_distance, rng):
        heading = self.pose[2]
        translation = signed_distance * np.array((math.cos(heading), math.sin(heading)))
        self.pose[:2] += translation
        self.pose[2] += true_delta[2]
        self._segment_xy += translation
        self._distance_driven += abs(signed_distance)
        if self._distance_driven >= NOISE.odom_reference_distance - 1e-9:
            self.pose[:2] += self._segment_xy * rng.normal(0, NOISE.odom_distance)
            self.pose[2] += rng.normal(0, NOISE.odom_heading)
            self._segment_xy.fill(0)
            self._distance_driven = 0.0
        self.pose[2] = wrap_angle(self.pose[2])
        return self.pose
