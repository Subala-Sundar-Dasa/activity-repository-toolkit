from __future__ import annotations

import csv
import shutil
import tempfile
import unittest
from pathlib import Path

from activity_repository_toolkit.audit import audit_repository
from activity_repository_toolkit.checkpoint import create_checkpoint, verify_checkpoint


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "minimal-repository"


class ToolkitTests(unittest.TestCase):
    def test_example_passes_audit(self) -> None:
        report = audit_repository(EXAMPLE)
        self.assertEqual("PASS", report["status"], report)

    def test_duplicate_primary_key_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "repo"
            shutil.copytree(EXAMPLE, repo)
            path = repo / "data" / "activities.csv"
            with path.open("a", encoding="utf-8", newline="") as handle:
                csv.writer(handle).writerow(["ACT-0001", "Duplicate", "Canonical"])
            report = audit_repository(repo)
            self.assertEqual("FAIL", report["status"])
            self.assertIn("PRIMARY_KEY_DUPLICATE", {item["code"] for item in report["findings"]})

    def test_checkpoint_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "checkpoint.zip"
            created = create_checkpoint(EXAMPLE, archive)
            verified = verify_checkpoint(archive)
            self.assertEqual("PASS", created["status"])
            self.assertEqual(5, created["files"])
            self.assertEqual("PASS", verified["status"], verified)


if __name__ == "__main__":
    unittest.main()
