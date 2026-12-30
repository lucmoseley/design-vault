# #770
import unittest

import lane_width


def width(free_mb, granted_mb=None, cores=8):
    return lane_width.width(free_mb, granted_mb, cores)


class Width(unittest.TestCase):
    def test_a_roomy_machine_takes_the_widest_measured(self):
        self.assertEqual(width(100_000, cores=32), 8)

    def test_no_more_lanes_than_cores(self):
        self.assertEqual(width(100_000, cores=4), 4)

    def test_free_memory_bounds_the_width(self):
        self.assertEqual(width(800 + 145 * 5), 5)
        self.assertEqual(width(800 + 145 * 5 - 1), 4)

    def test_the_grant_bounds_the_width(self):
        self.assertEqual(width(100_000, granted_mb=800 + 145 * 3), 3)

    def test_a_grant_past_free_memory_grants_nothing_more(self):
        self.assertEqual(width(800 + 145 * 2, granted_mb=100_000), 2)

    def test_a_machine_with_no_room_still_runs_one_lane(self):
        self.assertEqual(width(0), 1)


if __name__ == "__main__":
    unittest.main()
