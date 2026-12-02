"""The same 200 start poses for all experiment configurations."""

import csv

import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, label

from .config import START_SEED, WORLD


def make_starts(world, n=200, seed=START_SEED, *, closed_world=None):
    components, _ = label(world.true_free)
    main = np.bincount(components.ravel())[1:].argmax() + 1
    # Use real free floor for clearance in all unknown-cell modes.
    if closed_world is None:
        clearance = distance_transform_edt(world.true_free) * world.resolution
        safe = clearance >= WORLD.start_clearance
    else:
        # Distance from each candidate cell center to the nearest occupied cell square.
        radius = WORLD.start_clearance / world.resolution
        offsets = np.arange(-int(np.ceil(radius)), int(np.ceil(radius)) + 1)
        gap = np.maximum(np.abs(offsets) - 0.5, 0)
        too_close = gap[:, None]**2 + gap**2 < radius**2 - 1e-10
        walls = ~world.true_free | closed_world.occ
        safe = ~binary_dilation(walls, structure=too_close, border_value=1)
    cells = np.argwhere((components == main) & safe)[:, ::-1]
    rng = np.random.default_rng(seed)
    sample = cells[rng.choice(len(cells), size=n, replace=False)]
    return np.column_stack((world.grid_to_world(sample), rng.uniform(-np.pi, np.pi, n)))


def save_starts(path, starts):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("run_id", "x", "y", "heading_rad"))
        writer.writerows((run_id, *pose) for run_id, pose in enumerate(starts))
