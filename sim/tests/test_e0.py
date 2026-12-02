"""E0 checks, runnable with the standard library unittest runner."""

import unittest



class TestE0(unittest.TestCase):
    def test_ray_cast(self):
        from sim.experiments import raycast_check

        result = raycast_check()
        self.assertLessEqual(result.error, result.tolerance)

    def test_tracking(self):
        from sim.experiments import run_e0

        result = run_e0()
        self.assertGreaterEqual(result.tracking_fraction, 0.95)
        self.assertTrue(result.deterministic)


if __name__ == "__main__":
    unittest.main()
