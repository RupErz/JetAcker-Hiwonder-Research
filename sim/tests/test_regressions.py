"""Regression checks for blocked moves, odometry, and particle initialization."""

import unittest
import warnings

import numpy as np

from sim.amcl import ParticleFilter
from sim.config import WORLD
from sim.estimate import best_cluster
from sim.experiments import checkpoint_csv, run_one
from sim.mapio import Map
from sim.odometry import Odometry
from sim.policy import DrivingPolicy


def toy_world(occ):
    return Map.from_masks(occ, ~occ, ~occ, (0, 0, 0), 0.05, 2.0)


class SimulatorRegressions(unittest.TestCase):
    def test_blocked_reverse_returns_to_forward_driving(self):
        occ = np.zeros((40, 40), dtype=bool)
        occ[:, :5] = True
        world = toy_world(occ)
        policy = DrivingPolicy(reverse_remaining=4)
        steer, distance = policy.next_move(np.array([0.425, 1.0, 0.0]), world,
                                           np.random.default_rng(0), 1)
        self.assertEqual(steer, 0.0)
        self.assertEqual(distance, WORLD.step)
        self.assertEqual(policy.reverse_remaining, 0)

    def test_stuck_run_is_in_csv(self):
        occ = np.ones((11, 11), dtype=bool)
        occ[2:9, 2:9] = False
        world = toy_world(occ)
        trial = run_one(world, world, [0.275, 0.275, 0.0], 10, "front", 0,
                        tracking=True, run_id=7)
        self.assertEqual(trial[-1].outcome, "stuck")
        self.assertIn("no collision-free forward or reverse step", checkpoint_csv(trial))

    def test_run_that_cannot_start_is_in_csv(self):
        occ = np.ones((11, 11), dtype=bool)
        occ[5, 5] = False
        world = toy_world(occ)
        trial = run_one(world, world, [0.275, 0.275, 0.0], 10, "front", 0,
                        tracking=True, run_id=8)
        self.assertEqual(trial[-1].outcome, "cannot_start")
        self.assertIn("start footprint in collision", checkpoint_csv(trial))

    def test_odometry_applies_noise_once_per_quarter_metre(self):
        rng, reference = np.random.default_rng(12), np.random.default_rng(12)
        odom = Odometry()
        for i, ds in enumerate((0.05, 0.05, 0.05, -0.05), start=1):
            odom.step([ds, 0.0, 0.0], ds, rng)
            np.testing.assert_allclose(odom.pose, [(i if i < 4 else 2) * 0.05, 0, 0])
        expected_distance = 0.05 * (1 + reference.normal(0, 0.03))
        expected_angle = reference.normal(0, 0.02)
        odom.step([-0.05, 0.0, 0.0], -0.05, rng)
        np.testing.assert_allclose(odom.pose, [expected_distance, 0.0, expected_angle])
        self.assertEqual(rng.random(), reference.random())

    def test_global_sampling_uses_nav2_cell_coordinates(self):
        occ = np.ones((10, 10), dtype=bool)
        occ[3, 4] = False
        pf = ParticleFilter(toy_world(occ))
        pf.init_global(20, np.random.default_rng(42))
        np.testing.assert_allclose(pf.particles[:, :2], np.tile([0.20, 0.15], (20, 1)))

    def test_weighted_cluster_heading_emits_no_runtime_warnings(self):
        rng = np.random.default_rng(42)
        particles = rng.normal(0, (0.02, 0.02, 0.04), (3000, 3))
        weights = np.full(len(particles), 1 / len(particles))
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            estimate, _, _ = best_cluster(particles, weights)
        headings = particles[:, 2]
        expected = np.arctan2(np.sum(weights * np.sin(headings)),
                              np.sum(weights * np.cos(headings)))
        self.assertAlmostEqual(estimate[2], expected)

    def test_e3_door_joins_both_walls_and_excludes_nearby_starts(self):
        from sim.experiments import configurations, experiment_maps, suite_starts
        from sim.mapio import load_truth_map

        e3 = list(configurations())[-1]
        closed, field = experiment_maps(e3)
        original = load_truth_map()
        self.assertFalse(field.occ[100, 82])
        self.assertEqual(e3.name, "E3_fake_wall")
        self.assertTrue(closed.occ[90:111, 82:84].all())
        self.assertTrue(original.occ[[90, 109], 82:84].all())
        self.assertEqual(set(np.nonzero(closed.occ & ~original.occ)[1]), {82, 83})

        starts = suite_starts(e3.door)
        self.assertEqual(len(np.unique(starts[:, :2], axis=0)), 200)
        wall_centers = np.argwhere(~original.true_free | closed.occ)[:, ::-1] + 0.5
        for cell in original.world_to_local(starts[:, :2]) / original.resolution:
            gaps = np.maximum(np.abs(wall_centers - cell) - 0.5, 0)
            clearance = np.sqrt(np.min(np.sum(gaps**2, axis=1))) * original.resolution
            self.assertGreaterEqual(clearance, WORLD.start_clearance - 1e-12)

    def test_wall_likelihood_favors_the_true_pose_over_solid_unknown(self):
        from sim.config import LIDAR, PARAMS
        from sim.lidar import scan
        from sim.mapio import load_map
        from sim.sensor_model import likelihood_field_weights
        from sim.starts import make_starts

        wall = load_map(mode="wall_fix")
        true_pose = make_starts(wall)[0]
        inside = np.array([-0.765, -4.145, true_pose[2]])
        occupied = tuple(wall.world_to_grid(inside[:2])[::-1])
        self.assertTrue(wall.occ[occupied])
        measured = scan(wall, true_pose, np.random.default_rng(17))
        weights = likelihood_field_weights(np.vstack((true_pose, inside)), measured,
                                           LIDAR.bearings, wall, PARAMS)
        self.assertGreater(weights[0], weights[1])
        self.assertGreater(wall.dist[occupied], 0.2)
        self.assertEqual(weights[1], 0.0)

    def test_unknown_unknown_excludes_gray_only_from_global_sampling(self):
        from PIL import Image
        from sim.config import MAP_PATH
        from sim.experiments import configurations, experiment_maps

        experiment = next(exp for exp in configurations() if exp.mode == "unknown_unknown")
        truth, field = experiment_maps(experiment)
        with Image.open(MAP_PATH.with_suffix(".pgm")) as image:
            pixels = np.flipud(np.asarray(image))
        np.testing.assert_array_equal(field.free, pixels == 254)
        np.testing.assert_array_equal(field.occ, pixels == 0)
        np.testing.assert_array_equal(field.dist == 0, pixels == 0)
        np.testing.assert_array_equal(truth.occ, pixels != 254)
        np.testing.assert_array_equal(truth.free, pixels == 254)
        self.assertIsNone(field.wall_clearance)

    def test_e1_proposals_keep_truth_and_change_only_requested_filter_parts(self):
        from scipy.ndimage import binary_erosion
        from sim.experiments import E1_PROPOSALS, configurations, experiment_maps

        baseline = next(exp for exp in configurations() if exp.mode == "unknown_unknown")
        truth, field = experiment_maps(baseline)
        (_, footprint), (_, boundary) = [experiment_maps(exp) for exp in E1_PROPOSALS]
        for proposed in E1_PROPOSALS:
            self.assertEqual(proposed.n_particles, 3000)
            world, candidate = experiment_maps(proposed)
            np.testing.assert_array_equal(world.occ, truth.occ)
            np.testing.assert_array_equal(candidate.occ, field.occ)
            np.testing.assert_array_equal(candidate.free, field.free)
            self.assertIsNotNone(candidate.wall_clearance)
        np.testing.assert_array_equal(footprint.dist, field.dist)
        surface = field.occ & ~binary_erosion(field.occ, np.ones((3, 3)), border_value=1)
        np.testing.assert_array_equal(boundary.dist == 0, surface)
        np.testing.assert_array_equal(boundary.wall_clearance, footprint.wall_clearance)

    def test_apartment_truth_rejects_gray_center_without_changing_free_filter(self):
        from sim.experiments import configurations, experiment_maps

        baseline = next(exp for exp in configurations() if exp.name == "E1_3000_unknown_free")
        truth, field = experiment_maps(baseline)
        y, x = np.argwhere(field.free & ~field.true_free)[0]
        xy = truth.grid_to_world([x, y])
        self.assertTrue(field.free[y, x])
        self.assertTrue(truth.occ[y, x])
        with self.assertRaisesRegex(RuntimeError, "True pose"):
            run_one(truth, field, [*xy, 0.0], 10, "front", 0)

    def test_run_stops_when_a_move_enters_a_non_floor_cell(self):
        from unittest.mock import patch

        occ = np.zeros((20, 20), dtype=bool)
        occ[10, 11] = True
        world = toy_world(occ)
        start = [0.275, 0.525, 0.0]
        with patch.object(DrivingPolicy, "next_move", return_value=(0.0, 0.30)):
            with self.assertRaisesRegex(RuntimeError, "True pose"):
                run_one(world, world, start, 10, "front", 0, tracking=True)

    def test_apartment_truth_lidar_uses_black_and_closed_door_cells_only(self):
        from PIL import Image
        from sim.config import MAP_PATH
        from sim.experiments import configurations, experiment_maps
        from sim.mapio import load_truth_map

        with Image.open(MAP_PATH.with_suffix(".pgm")) as image:
            pixels = np.flipud(np.asarray(image))
        truth = load_truth_map()
        np.testing.assert_array_equal(truth.occ, pixels != 254)
        np.testing.assert_array_equal(truth.lidar_occ, pixels == 0)
        e3 = next(exp for exp in configurations() if exp.door)
        closed, original = experiment_maps(e3)
        self.assertTrue(closed.lidar_occ[90:111, 82:84].all())
        self.assertFalse(original.occ[100, 82])
        added = closed.lidar_occ & ~truth.lidar_occ
        self.assertEqual(int(added.sum()), 36)
        self.assertEqual(set(np.nonzero(added)[1]), {82, 83})

    def test_lidar_passes_gray_motion_obstacles_and_hits_black(self):
        from dataclasses import replace
        from unittest.mock import patch

        from sim.config import LIDAR, NOISE
        from sim.lidar import scan

        occupancy = np.zeros((10, 20), dtype=bool)
        occupancy[:, [6, 14]] = True
        black = np.zeros_like(occupancy)
        black[:, 14] = True
        floor = ~occupancy
        world = Map.from_masks(occupancy, floor, floor, (0, 0, 0), 0.05, 2.0,
                               lidar_occ=black)
        spec = replace(LIDAR, angle_min=0.0, mount_xy=(0.0, 0.0), mount_yaw=0.0,
                       valid_mask=np.ones(1, dtype=bool), range_min=0.0)
        with patch("sim.lidar.NOISE", replace(NOISE, lidar_sigma=0.0, lidar_dropout=0.0)):
            ranges = scan(world, [0.175, 0.275, 0.0], np.random.default_rng(0), spec=spec)
        self.assertAlmostEqual(ranges[0], 0.525)
