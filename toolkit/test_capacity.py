import unittest
from capacity import Resources, remaining, fixed_node_slots, basic_hpa, allowed_disruptions, simple_spread


class CapacityTests(unittest.TestCase):
    def test_slots_cpu(self):
        self.assertEqual(Resources(1400, 1600).slots(Resources(300, 256)), 4)

    def test_slots_memory(self):
        self.assertEqual(Resources(2000, 600).slots(Resources(300, 256)), 2)

    def test_fragmented_totals(self):
        self.assertEqual(fixed_node_slots([Resources(700, 100), Resources(100, 700)], Resources(400, 400)), 0)

    def test_remaining(self):
        self.assertEqual(remaining(Resources(1800, 3072), Resources(400, 1024)), Resources(1400, 2048))

    def test_overcommit_model(self):
        self.assertEqual(remaining(Resources(100, 100), Resources(200, 50)), Resources(0, 50))

    def test_invalid_requests(self):
        with self.assertRaises(ValueError):
            Resources(100, 100).slots(Resources(0, 5))

    def test_invalid_resources(self):
        with self.assertRaises(ValueError):
            Resources(-1, 10)

    def test_hpa_up(self):
        self.assertEqual(basic_hpa(4, 75, 50, 2, 10), 6)

    def test_hpa_round_up(self):
        self.assertEqual(basic_hpa(3, 51, 50, 2, 10), 4)

    def test_hpa_clamp(self):
        self.assertEqual(basic_hpa(4, 200, 50, 2, 8), 8)
        self.assertEqual(basic_hpa(4, 0, 50, 2, 8), 2)

    def test_hpa_invalid(self):
        with self.assertRaises(ValueError):
            basic_hpa(4, 75, 0, 2, 10)

    def test_disruptions(self):
        self.assertEqual(allowed_disruptions(3, 2), 1)
        self.assertEqual(allowed_disruptions(1, 2), 0)

    def test_spread(self):
        self.assertEqual(simple_spread([2, 1, 0], 1), [2])

    def test_spread_balanced(self):
        self.assertEqual(simple_spread([1, 1], 1), [0, 1])

    def test_spread_invalid(self):
        with self.assertRaises(ValueError):
            simple_spread([], 1)
