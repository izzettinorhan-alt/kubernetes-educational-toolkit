import unittest
from reconcile_plan import Desired, Observed, plan


class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.d = Desired("uid-a", 2, 3)

    def test_create(self):
        self.assertEqual(plan(self.d, None), {"action": "create", "replicas": 2})

    def test_conflict(self):
        self.assertEqual(plan(self.d, Observed("uid-b", 1, 1)), {"action": "conflict"})

    def test_unowned(self):
        self.assertEqual(plan(self.d, Observed("", 2, 2)), {"action": "conflict"})

    def test_update(self):
        self.assertEqual(plan(self.d, Observed("uid-a", 1, 1)), {"action": "update", "replicas": 2})

    def test_observe(self):
        self.assertEqual(plan(self.d, Observed("uid-a", 2, 1)), {"action": "observe", "ready": 1})

    def test_convergence(self):
        self.assertEqual(plan(self.d, Observed("uid-a", 2, 2)), {"action": "noop", "observedGeneration": 3})

    def test_repeat_noop(self):
        o = Observed("uid-a", 2, 2)
        self.assertEqual(plan(self.d, o), plan(self.d, o))

    def test_scaledown_transition(self):
        self.assertEqual(plan(self.d, Observed("uid-a", 2, 3))["action"], "observe")

    def test_generation(self):
        self.assertEqual(plan(Desired("uid-a", 2, 4), Observed("uid-a", 2, 2))["observedGeneration"], 4)

    def test_invalid_desired(self):
        for args in [("", 2, 3), ("x", 0, 1), ("x", 7, 1), ("x", 2, 0)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Desired(*args)

    def test_invalid_observed(self):
        with self.assertRaises(ValueError):
            Observed("x", 2, -1)
