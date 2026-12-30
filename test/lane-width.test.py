import unittest

import lane_width


def holding(lanes):
    return lane_width.BASE_MB + lane_width.LANE_MB * lanes


def with_margin(mb):
    return -(-mb * (100 + lane_width.MARGIN_PCT) // 100)


def width(free_mb, charged_mb=None):
    environ = {} if charged_mb is None else {"VAULT_SUITE_MB": str(charged_mb)}
    return lane_width.width(environ, free_mb)


class Width(unittest.TestCase):
    def test_a_roomy_machine_takes_the_widest_measured(self):
        self.assertEqual(width(100_000), lane_width.MOST)

    def test_free_memory_bounds_a_run_by_hand_with_a_margin(self):
        self.assertEqual(width(with_margin(holding(5))), 5)
        self.assertEqual(width(with_margin(holding(5)) - 1), 4)

    def test_the_lanes_charge_bounds_the_width(self):
        self.assertEqual(width(100_000, charged_mb=holding(3)), 3)

    def test_a_charge_past_free_memory_grants_nothing_more(self):
        self.assertEqual(width(holding(2), charged_mb=100_000), 2)

    def test_a_charged_run_takes_no_margin_off_free_memory(self):
        self.assertEqual(width(holding(6), charged_mb=100_000), 6)

    def test_an_empty_charge_is_no_charge(self):
        self.assertEqual(width(with_margin(holding(3)), charged_mb=""), 3)

    def test_a_machine_with_no_room_still_runs_one_lane(self):
        self.assertEqual(width(0), 1)


if __name__ == "__main__":
    unittest.main()
