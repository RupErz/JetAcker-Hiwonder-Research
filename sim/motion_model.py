"""Nav2 Humble's differential drive model, vectorized over particles."""

import numpy as np

from .geom import angle_diff


# nav2_amcl/src/motion_model/differential_motion_model.cpp:
# DifferentialMotionModel::odometryUpdate
def odometry_update(particles, odom_pose, delta, alphas, rng):
    dx, dy, dtheta = delta
    a1, a2, a3, a4, _ = alphas
    trans = np.hypot(dx, dy)
    old_heading = odom_pose[2] - dtheta
    rot1 = 0.0 if trans < 0.01 else angle_diff(np.arctan2(dy, dx), old_heading)
    rot2 = angle_diff(dtheta, rot1)
    rot1n = min(abs(angle_diff(rot1, 0)), abs(angle_diff(rot1, np.pi)))
    rot2n = min(abs(angle_diff(rot2, 0)), abs(angle_diff(rot2, np.pi)))

    n = len(particles)
    rot1_hat = angle_diff(rot1, rng.normal(0, np.sqrt(a1 * rot1n**2 + a2 * trans**2), n))
    trans_hat = trans - rng.normal(0, np.sqrt(a3 * trans**2 + a4 * rot1n**2 + a4 * rot2n**2), n)
    rot2_hat = angle_diff(rot2, rng.normal(0, np.sqrt(a1 * rot2n**2 + a2 * trans**2), n))
    direction = particles[:, 2] + rot1_hat
    particles[:, 0] += trans_hat * np.cos(direction)
    particles[:, 1] += trans_hat * np.sin(direction)
    particles[:, 2] += rot1_hat + rot2_hat
    return particles
