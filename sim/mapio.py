"""Read Nav2 trinary maps and keep grid coordinates in the map frame."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image
import yaml
from scipy.ndimage import binary_erosion, distance_transform_edt

from .config import BASELINE_MODE, MAP_PATH, PARAMS, UNKNOWN_MODE_LABELS


@dataclass(frozen=True)
class Map:
    occ: np.ndarray
    free: np.ndarray
    dist: np.ndarray
    true_free: np.ndarray
    origin: tuple
    resolution: float
    max_dist: float
    wall_clearance: Optional[np.ndarray] = None
    boundary_seeds: bool = False
    lidar_occ: Optional[np.ndarray] = None

    @classmethod
    def from_masks(cls, occ, free, true_free, origin, resolution, max_dist, *,
                   footprint_check=False, boundary_seeds=False, lidar_occ=None):
        sources = occ
        wall_clearance = None
        if boundary_seeds:
            # Only the boundary of a filled region can produce first lidar returns.
            interior = binary_erosion(occ, structure=np.ones((3, 3), bool), border_value=1)
            sources = occ & ~interior
        if footprint_check:
            if occ.any():
                wall_clearance = np.where(
                    occ, 0.5 - distance_transform_edt(occ), distance_transform_edt(~occ) - 0.5
                ) * resolution
            else:
                wall_clearance = np.full(occ.shape, max_dist)
        dist = (distance_transform_edt(~sources) * resolution if sources.any()
                else np.full(occ.shape, max_dist))
        return cls(occ, free, np.minimum(dist, max_dist), true_free, origin, resolution,
                   max_dist, wall_clearance, boundary_seeds, lidar_occ)

    def world_to_local(self, xy):
        points = np.asarray(xy) - self.origin[:2]
        c, s = np.cos(self.origin[2]), np.sin(self.origin[2])
        x, y = np.moveaxis(points, -1, 0)
        return np.stack((c * x + s * y, -s * x + c * y), axis=-1)

    def world_to_grid(self, xy):
        """Return integer (column, row), with grid row zero at the bottom."""
        return np.floor(self.world_to_local(xy) / self.resolution).astype(np.intp)

    def grid_to_world(self, xy, *, amcl=False):
        # AMCL's MAP_WXGX/MAP_WYGY use the YAML origin as the center of cell zero.
        offset = 0.0 if amcl else 0.5
        points = (np.asarray(xy) + offset) * self.resolution
        c, s = np.cos(self.origin[2]), np.sin(self.origin[2])
        x, y = np.moveaxis(points, -1, 0)
        return np.stack((c * x - s * y, s * x + c * y), axis=-1) + self.origin[:2]

    def contains(self, grid):
        grid = np.asarray(grid)
        return np.all((grid >= 0) & (grid < self.occ.shape[::-1]), axis=-1)

    def with_extra_wall(self, p0, p1, *, thickness_cells=1):
        from .raycast import grid_segment

        start, end = self.world_to_local([p0, p1]) / self.resolution
        if thickness_cells < 1:
            raise ValueError("Wall thickness must be positive")
        direction = end - start
        length = np.linalg.norm(direction)
        if length == 0:
            raise ValueError("Wall endpoints must be distinct")
        normal = np.array((-direction[1], direction[0])) / length
        offsets = np.arange(thickness_cells) - (thickness_cells - 1) / 2
        cells = np.concatenate([
            grid_segment(start + offset * normal, end + offset * normal)
            for offset in offsets
        ])
        if not self.contains(cells).all():
            raise ValueError("Door endpoints must lie inside the map")
        x, y = cells.T
        occ = self.occ.copy()
        occ[y, x] = True
        lidar_occ = None
        if self.lidar_occ is not None:
            lidar_occ = self.lidar_occ.copy()
            lidar_occ[y, x] = True
        return self.from_masks(occ, self.free & ~occ, self.true_free & ~occ, self.origin,
                               self.resolution, self.max_dist,
                               footprint_check=self.wall_clearance is not None,
                               boundary_seeds=self.boundary_seeds,
                               lidar_occ=lidar_occ)


def _read_map(yaml_path):
    path = Path(yaml_path)
    meta = yaml.safe_load(path.read_text())
    if meta.get("mode", "trinary") != "trinary":
        raise ValueError("Expected a Nav2 trinary map")
    with Image.open(path.parent / meta["image"]) as image:
        pixels = np.flipud(np.asarray(image.convert("L"))).copy()
    return meta, pixels


def load_map(yaml_path=MAP_PATH, mode=BASELINE_MODE,
             max_dist=PARAMS.laser_likelihood_max_dist, *,
             footprint_check=False, boundary_seeds=False):
    if mode not in UNKNOWN_MODE_LABELS:
        raise ValueError(f"Unknown cell mode: {mode}")
    meta, pixels = _read_map(yaml_path)
    shade = pixels / 255.0
    probability = shade if int(meta["negate"]) else (255.0 - pixels) / 255.0
    # nav2_map_server/src/map_io.cpp: loadMapFromFile (Trinary).
    occ = probability > float(meta["occupied_thresh"])
    free = probability < float(meta["free_thresh"])
    if mode == "unknown_unknown":
        # The corrected trinary map explicitly preserves gray as unknown.
        free = pixels == 254
        occ = pixels == 0
    elif mode == "wall_fix":
        free &= pixels != 205
        occ = ~free
    origin = tuple(meta["origin"])
    return Map.from_masks(occ, free, (pixels == 254) & free, origin,
                          float(meta["resolution"]), max_dist,
                          footprint_check=footprint_check or mode == "wall_fix",
                          boundary_seeds=boundary_seeds or mode == "wall_fix")


def load_truth_map():
    """Use surveyed floor for motion and black cells for lidar returns."""
    meta, pixels = _read_map(MAP_PATH)
    floor = pixels == 254
    return Map.from_masks(~floor, floor, floor, tuple(meta["origin"]),
                          float(meta["resolution"]), PARAMS.laser_likelihood_max_dist,
                          lidar_occ=pixels == 0)
