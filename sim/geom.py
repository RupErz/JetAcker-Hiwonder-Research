"""SE(2) helpers used by the world and filter."""

import numpy as np


def wrap_angle(angle):
    return (angle + np.pi) % (2 * np.pi) - np.pi


# nav2_amcl/include/nav2_amcl/angleutils.hpp: angleutils::angle_diff
def angle_diff(a, b):
    d1 = np.arctan2(np.sin(a), np.cos(a)) - np.arctan2(np.sin(b), np.cos(b))
    d2 = np.where(d1 > 0, -1, 1) * (2 * np.pi - np.abs(d1))
    return np.where(np.abs(d1) < np.abs(d2), d1, d2)


def compose(pose, local_pose):
    x, y, heading = np.moveaxis(np.asarray(pose), -1, 0)
    dx, dy, turn = local_pose
    c, s = np.cos(heading), np.sin(heading)
    return np.stack((x + c * dx - s * dy, y + s * dx + c * dy, heading + turn), axis=-1)
