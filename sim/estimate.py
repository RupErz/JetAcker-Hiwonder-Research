"""Best-weight connected cluster of occupied AMCL pose bins."""

import numpy as np
from scipy.ndimage import label

BIN_SIZE = np.array((0.5, 0.5, np.deg2rad(10)))
NEIGHBORS = np.ones((3, 3, 3), dtype=bool)


# nav2_amcl/src/pf/pf_kdtree.c: pf_kdtree_insert, pf_kdtree_cluster_node;
# src/pf/pf.c: pf_cluster_stats; src/amcl_node.cpp: AmclNode::getMaxWeightHyp
def best_cluster(particles, weights):
    # Keep raw headings in the keys. Bins across ±pi are not adjacent.
    keys = np.floor(particles / BIN_SIZE).astype(np.intp)
    keys, inverse = np.unique(keys, axis=0, return_inverse=True)
    keys -= keys.min(axis=0)
    occupied = np.zeros(tuple(keys.max(axis=0) + 1), dtype=bool)
    occupied[tuple(keys.T)] = True
    labels, _ = label(occupied, structure=NEIGHBORS)
    membership = labels[tuple(keys.T)][inverse]
    cluster_weights = np.bincount(membership, weights=weights)
    best = membership == cluster_weights.argmax()
    w = weights[best]
    xy = np.average(particles[best, :2], weights=w, axis=0)
    headings = particles[best, 2]
    # Explicit reductions avoid spurious floating-point flags from Accelerate's dot.
    theta = np.arctan2(np.sum(w * np.sin(headings)), np.sum(w * np.cos(headings)))
    # Weighted RMS position spread of the full particle cloud about its mean.
    cloud = particles[:, :2]
    displacement = cloud - np.average(cloud, weights=weights, axis=0)
    spread = np.sqrt(np.average(np.sum(displacement**2, axis=1), weights=weights))
    return np.array((*xy, theta)), w.sum() / weights.sum(), spread
