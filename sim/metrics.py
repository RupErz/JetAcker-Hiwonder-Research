"""Checkpoint errors and outcome labels."""

import numpy as np

from .config import THRESH
from .geom import angle_diff


def errors(estimate, truth):
    return (float(np.linalg.norm(estimate[:2] - truth[:2])),
            float(abs(np.rad2deg(angle_diff(estimate[2], truth[2])))))


def classify(pos_err, heading_err, confidence):
    if pos_err > THRESH.position:
        outcome = "wrong_place"
    elif heading_err > THRESH.heading:
        outcome = "wrong_direction"
    else:
        outcome = "correct"
    return (outcome, outcome == "wrong_direction" and heading_err > THRESH.flip,
            outcome != "correct" and confidence >= THRESH.confidence)


def lock_in(checkpoint_labels):
    """Return the first distance in the final uninterrupted correct streak."""
    result = None
    for distance, outcome in reversed(checkpoint_labels):
        if outcome != "correct":
            break
        result = distance
    return result
