"""Seeded steering choices with lookahead and a reverse escape."""

from dataclasses import dataclass

from .config import WORLD
from .vehicle import arc_free


@dataclass
class DrivingPolicy:
    steer: float = 0.0
    reverse_steer: float = 0.0
    reverse_remaining: int = 0

    def next_move(self, pose, world, rng, steps_driven):
        """Return a collision-free (steer, signed step), or None if stuck."""
        options = (-WORLD.max_steer, 0.0, WORLD.max_steer)
        if steps_driven % round(WORLD.steer_interval / WORLD.step) == 0:
            self.steer = float(rng.choice(options))

        reversing = self.reverse_remaining > 0
        if reversing:
            if arc_free(world, pose, self.reverse_steer, -WORLD.step):
                self.reverse_remaining -= 1
                return self.reverse_steer, -WORLD.step
            self.reverse_remaining = 0

        # A blocked reverse returns to the same forward lookahead used normally.
        if arc_free(world, pose, self.steer):
            return self.steer, WORLD.step
        alternatives = [angle for angle in options if angle != self.steer]
        forward = (self.steer, *rng.permutation(alternatives))
        for steer in forward[1:]:
            if arc_free(world, pose, steer):
                self.steer = float(steer)
                return self.steer, WORLD.step

        preferred_reverse = -self.steer
        if not reversing and arc_free(world, pose, preferred_reverse, -WORLD.step):
            return self._start_reverse(preferred_reverse)

        # A blocked 0.5 m lookahead can still allow a safe 0.05 m move.
        for steer in forward:
            if arc_free(world, pose, steer, WORLD.step):
                self.steer = float(steer)
                return self.steer, WORLD.step

        # Exhaust the remaining reverse options before declaring the robot stuck.
        reverse = (preferred_reverse, *(angle for angle in options if angle != preferred_reverse))
        blocked_reverse = self.reverse_steer if reversing else preferred_reverse
        for steer in reverse:
            if steer != blocked_reverse and arc_free(world, pose, steer, -WORLD.step):
                return self._start_reverse(steer)
        return None

    def _start_reverse(self, steer):
        self.reverse_steer = steer
        self.reverse_remaining = round(WORLD.reverse_length / WORLD.step) - 1
        return steer, -WORLD.step
