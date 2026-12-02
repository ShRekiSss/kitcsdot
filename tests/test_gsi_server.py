import json
import os
import tempfile
import unittest
import urllib.request

from core.gsi_server import GSIServer


class TestGSIServer(unittest.TestCase):
    def setUp(self):
        self.payloads = []
        self.server = GSIServer(0, "/cs2", self.payloads.append)
        self.server.start()

    def tearDown(self):
        self.server.stop()

    def _post(self, data):
        url = f"http://127.0.0.1:{self.server.port}/cs2"
        request = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, response.read().decode("utf-8")

    def test_accepts_payload(self):
        data = {"map": {"name": "de_dust2", "phase": "live"}}
        status, body = self._post(data)
        self.assertEqual(status, 200)
        self.assertIn("ok", body)
        self.assertEqual(self.payloads[-1]["map"]["name"], "de_dust2")

    def test_multiple_payloads(self):
        for i in range(3):
            self._post({"round": i})
        self.assertEqual(len(self.payloads), 3)

    def test_write_cfg(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = GSIServer.write_cfg(tmp, 33000, "/cs2")
            self.assertTrue(os.path.exists(path))
            with open(path, encoding="utf-8") as f:
                text = f.read()
            self.assertIn("127.0.0.1:33000/cs2", text)
            self.assertIn("allplayers_match_stats", text)


if __name__ == "__main__":
    unittest.main()
