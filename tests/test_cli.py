import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CliTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.cwd = self._tmp.name
        self.data = Path(self.cwd, "expenses.json")

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, *args):
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        return subprocess.run(
            [sys.executable, "-m", "money_harness", *args],
            cwd=self.cwd,
            env=env,
            capture_output=True,
            text=True,
        )

    def test_add_rounds_half_up_to_cents(self):
        r = self.run_cli("add", "1.005", "lunch")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(self.data.read_text())[0]["amount"], 1.01)
        self.assertEqual(self.run_cli("total").stdout.strip(), "1.01")

    def test_rejects_amount_that_rounds_to_zero(self):
        r = self.run_cli("add", "0.001", "tiny")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.data.exists())

    def test_corrupt_file_fails_cleanly(self):
        for bad in ("{bad", '{"a": 1}', '[{"amount": "x", "note": "", "date": ""}]'):
            self.data.write_text(bad)
            r = self.run_cli("list")
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("Traceback", r.stderr)
            self.assertTrue(r.stderr.startswith("error:"))
            self.assertEqual(self.data.read_text(), bad)


if __name__ == "__main__":
    unittest.main()
