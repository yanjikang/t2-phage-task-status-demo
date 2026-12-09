import json
import re
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from demo import Task, make_server


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.time = 0
        self.task = Task(lambda: self.time)

    def test_cancel_releases_then_creates_fresh_run(self):
        self.assertTrue(self.task.command("start"))
        self.time = 2
        self.assertTrue(self.task.command("cancel"))
        self.assertFalse(self.task.command("start"))
        self.assertTrue(self.task.snapshot()["slotOccupied"])
        self.time = 3
        self.assertEqual(self.task.snapshot()["state"], "cancelled")
        self.assertFalse(self.task.snapshot()["slotOccupied"])
        self.assertTrue(self.task.command("start"))
        result = self.task.snapshot()
        self.assertEqual((result["run"], result["progress"]), (2, 0))
        self.assertEqual([e["state"] for e in result["events"]],
                         ["running", "cancelling", "cancelled", "running"])

    def test_completion_and_illegal_actions(self):
        self.assertFalse(self.task.command("cancel"))
        self.assertTrue(self.task.command("start"))
        self.assertFalse(self.task.command("start"))
        self.time = 9
        self.assertFalse(self.task.command("cancel"))
        result = self.task.snapshot()
        self.assertEqual((result["state"], result["progress"], result["slotOccupied"]),
                         ("succeeded", 100, False))


class IntegrationTests(unittest.TestCase):
    def test_loopback_entry_and_controls(self):
        server = make_server(0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            with urlopen(base + "/", timeout=3) as response:
                page = response.read().decode()
            token, = re.search(r'name="demo-token" content="([^"]+)"', page).groups()

            def status(path, action=False, secret=token):
                req = Request(base + path, method="POST" if action else "GET",
                              headers={"X-Demo-Token": secret} if action else {})
                with urlopen(req, timeout=3) as response:
                    return json.load(response)

            self.assertEqual(status("/api/status")["state"], "idle")
            with self.assertRaises(HTTPError) as err:
                status("/api/start", True, "")
            self.assertEqual(err.exception.code, 403)
            self.assertEqual(status("/api/start", True)["state"], "running")
            with self.assertRaises(HTTPError) as err:
                status("/api/start", True)
            self.assertEqual(err.exception.code, 409)
            self.assertEqual(status("/api/cancel", True)["state"], "cancelling")
        finally:
            server.shutdown()
            thread.join(3)
            server.server_close()


if __name__ == "__main__":
    unittest.main()
