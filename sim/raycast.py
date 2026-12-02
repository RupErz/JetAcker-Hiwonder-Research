"""Vectorized grid traversal for ranges to occupied cell boundaries."""

import numpy as np


def cast(occ, origins, angles, max_range, resolution=1.0):
    """Cast from metric grid-local origins. Exiting the grid gives no hit."""
    angles = np.asarray(angles)
    if angles.size == 0:
        return np.empty(angles.shape)
    starts = np.broadcast_to(origins, angles.shape + (2,)).reshape(-1, 2) / resolution
    direction = np.column_stack((np.cos(angles.ravel()), np.sin(angles.ravel())))
    cells = np.floor(starts).astype(np.intp)
    step = np.sign(direction).astype(np.intp)
    gap = np.where(step > 0, cells + 1 - starts, starts - cells)
    with np.errstate(divide="ignore", invalid="ignore"):
        crossing = np.where(direction != 0, gap / np.abs(direction), np.inf)
        interval = 1 / np.abs(direction)
    ranges = np.full(angles.size, np.inf)
    travelled = np.zeros_like(ranges)
    active = np.ones(len(ranges), dtype=bool)
    height, width = occ.shape
    while active.any():
        x, y = cells.T
        active &= (x >= 0) & (x < width) & (y >= 0) & (y < height)
        active &= travelled <= max_range / resolution
        ids = np.flatnonzero(active)
        hits = ids[occ[y[ids], x[ids]]]
        ranges[hits] = travelled[hits] * resolution
        active[hits] = False
        ids = np.flatnonzero(active)
        x_first = crossing[ids, 0] <= crossing[ids, 1]
        y_first = crossing[ids, 1] <= crossing[ids, 0]
        travelled[ids] = np.min(crossing[ids], axis=1)
        for axis, advance in enumerate((x_first, y_first)):
            moving = ids[advance]
            cells[moving, axis] += step[moving, axis]
            crossing[moving, axis] += interval[moving, axis]
    return ranges.reshape(angles.shape)


def grid_segment(start, end):
    """Return the cells traversed by a finite line segment in grid units."""
    cell = np.floor(start).astype(int)
    last = np.floor(end).astype(int)
    delta = end - start
    step = np.sign(delta).astype(int)
    with np.errstate(divide="ignore", invalid="ignore"):
        crossing = np.where(step != 0, (cell + (step > 0) - start) / delta, np.inf)
        interval = np.abs(1 / delta)
    cells = [cell.copy()]
    while np.any(cell != last):
        remaining = cell != last
        next_crossing = np.min(crossing[remaining])
        advance = remaining & (crossing == next_crossing)
        cell[advance] += step[advance]
        crossing[advance] += interval[advance]
        cells.append(cell.copy())
    return np.array(cells)
