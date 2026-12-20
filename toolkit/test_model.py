import unittest
from model import Observation


class ModelTests(unittest.TestCase):
    def test_missing_replica(self):
        o = Observation(3, 2, 2, 90, 100)
        self.assertEqual(o.replica_gap, 1)
        self.assertEqual(o.readiness_gap, 1)

    def test_existing_not_ready(self):
        o = Observation(3, 3, 1, 95, 100)
        self.assertEqual(o.replica_gap, 0)
        self.assertEqual(o.readiness_gap, 2)

    def test_ready_not_healthy(self):
        o = Observation(3, 3, 3, 72, 100)
        self.assertEqual(o.readiness_gap, 0)
        self.assertAlmostEqual(o.request_success_ratio, .72)

    def test_no_traffic(self):
        self.assertIsNone(Observation(3, 3, 3, 0, 0).request_success_ratio)

    def test_rollout_surge(self):
        self.assertEqual(Observation(3, 4, 3, 100, 100).replica_gap, -1)

    def test_invalid_counts(self):
        for args in [(3, 2, 3, 0, 0), (3, 3, 3, 2, 1),
                     (-1, 0, 0, 0, 0), (True, 1, 1, 1, 1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Observation(*args)


if __name__ == "__main__":
    unittest.main()
