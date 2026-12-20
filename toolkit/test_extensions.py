import json
from pathlib import Path
import unittest

from ownership import index_objects, direct_dependents
from preflight import inspect_tools, all_present


class ToolTests(unittest.TestCase):
    def test_preflight_missing(self):
        result = inspect_tools(("docker", "kind"), lambda x: "/bin/docker" if x == "docker" else None)
        self.assertEqual(result, {"docker": "/bin/docker", "kind": None})
        self.assertFalse(all_present(result))

    def test_preflight_present(self):
        self.assertTrue(all_present(inspect_tools(("a", "b"), lambda x: "/bin/" + x)))

    def test_empty_requirements(self):
        self.assertFalse(all_present({}))

    def setUp(self):
        self.fixture = json.loads(Path(__file__).with_name("ownership_fixture.json").read_text())
        self.index = index_objects(self.fixture)

    def test_deployment_dependents(self):
        self.assertEqual(direct_dependents(self.index, "d1"), ["r1"])

    def test_replicaset_dependents(self):
        self.assertEqual(direct_dependents(self.index, "r1"), ["p1", "p2"])

    def test_service_not_owner(self):
        self.assertEqual(direct_dependents(self.index, "s1"), [])

    def test_unknown_uid(self):
        with self.assertRaises(KeyError):
            direct_dependents(self.index, "missing")

    def test_duplicate_uid(self):
        with self.assertRaises(ValueError):
            index_objects(self.fixture + [self.fixture[0]])

    def test_invalid_uid(self):
        with self.assertRaises(ValueError):
            index_objects([{"metadata": {"uid": ""}}])
