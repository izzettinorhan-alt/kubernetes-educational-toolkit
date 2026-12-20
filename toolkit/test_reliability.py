from fractions import Fraction
import unittest
from reliability import sli, error_budget, nearest_rank, quorum, tolerable_failures
from observe_lab import exercise


class ReliabilityTests(unittest.TestCase):
    def test_sli(self):
        self.assertEqual(sli(9970,10000), Fraction(997,1000))

    def test_empty(self):
        self.assertIsNone(sli(0,0))
        self.assertIsNone(error_budget(0, 0, 9990))

    def test_inconsistent(self):
        with self.assertRaises(ValueError):
            sli(5,4)

    def test_budget(self):
        result = error_budget(9970,10000,9990)
        self.assertEqual(result["allowed_failures"],10)
        self.assertEqual(result["remaining"],-20)
        self.assertEqual(result["burn_rate"],3)
        self.assertFalse(result["meets_target"])

    def test_exact_target(self):
        self.assertTrue(error_budget(9990,10000,9990)["meets_target"])

    def test_fractional_allowance(self):
        self.assertEqual(error_budget(3,3,9990)["allowed_failures"], Fraction(3,1000))

    def test_bad_target(self):
        with self.assertRaises(ValueError):
            error_budget(1,1,10000)

    def test_percentile(self):
        self.assertEqual(nearest_rank([5,2,1,4,3],95),5)
        self.assertEqual(nearest_rank([5,2,1,4,3],50),3)

    def test_missing_percentile(self):
        self.assertIsNone(nearest_rank([],95))

    def test_bad_percentile(self):
        with self.assertRaises(ValueError):
            nearest_rank([1],0)

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            nearest_rank([float("nan")],95)

    def test_quorum(self):
        self.assertEqual([quorum(n) for n in (1,3,4,5)], [1,2,3,3])

    def test_failure_budget(self):
        self.assertEqual([tolerable_failures(n) for n in (1,3,4,5)], [0,1,1,2])

    def test_invalid_quorum(self):
        with self.assertRaises(ValueError):
            quorum(0)

    def test_real_http_observation(self):
        result = exercise()
        self.assertEqual(result["eligible"],6)
        self.assertEqual(result["good"],3)
        self.assertEqual(result["ratio"],"1/2")
        self.assertEqual([r["status"] for r in result["observations"] if r["path"]=="/live"],[200,200])
        self.assertEqual([r["status"] for r in result["observations"] if r["mode"]=="broken" and r["path"]=="/track"],[503]*3)
