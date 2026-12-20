import json
import threading
import unittest
from urllib.request import urlopen
from urllib.error import HTTPError

from dockline import make_server, response
from workload_math import budget_value, rollout_bounds


class RolloutTests(unittest.TestCase):
    def test_three_replicas(self):
        self.assertEqual(rollout_bounds(3, "25%", "25%"), (3, 4))

    def test_eight_replicas(self):
        self.assertEqual(rollout_bounds(8, "25%", "25%"), (6, 10))

    def test_exact_counts(self):
        self.assertEqual(rollout_bounds(5, 1, 2), (4, 7))

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            budget_value("-1%", 3, False)

    def test_zero_effective(self):
        with self.assertRaises(ValueError):
            rollout_bounds(3, 0, 0)

    def test_zero_replicas(self):
        self.assertEqual(rollout_bounds(0, "25%", "25%"), (0, 0))


class AppTests(unittest.TestCase):
    def test_track_response(self):
        status, body = response("/track", "normal", "demo")
        self.assertEqual(status, 200)
        self.assertEqual(body["instance"], "demo")

    def test_bad_mode(self):
        self.assertEqual(response("/ready", "broken", "demo")[0], 503)
        self.assertEqual(response("/live", "broken", "demo")[0], 200)
        self.assertEqual(response("/track", "broken", "demo")[0], 503)

    def test_unknown_path(self):
        self.assertEqual(response("/missing", "normal", "demo")[0], 404)

    def test_http_live_and_readiness(self):
        with make_server("127.0.0.1", 0, "broken") as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                with urlopen(base + "/live", timeout=3) as r:
                    self.assertEqual(r.status, 200)
                    self.assertTrue(json.load(r)["alive"])
                with self.assertRaises(HTTPError) as exc:
                    urlopen(base + "/ready", timeout=3)
                self.assertEqual(exc.exception.code, 503)
                exc.exception.close()
            finally:
                server.shutdown()
                thread.join()
