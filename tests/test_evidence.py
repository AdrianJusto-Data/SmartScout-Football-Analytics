"""Tests on the unchanged fictional data and registered model artifacts."""
import contextlib
import io
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import evaluate_demo as evidence


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, cls.engine = evidence.load_registered_engine()
        cls.rows = evidence.fixture_rows()
        cls.prepared = cls.engine.prepare(cls.rows)
        cls.report, cls.logs = evidence.evaluate()

    def test_registry_and_fixture(self):
        self.assertEqual(self.registry["artifacts"]["OD003"]["models"][0]["status"], "experimental-baseline")
        self.assertEqual(len(self.rows), 60)
        self.assertTrue(all(x["source"] == "synthetic-od003" and x["season"] == "DEMO" for x in self.rows))
        self.assertEqual(len({x["record_id"] for x in self.rows}), 60)
        self.assertEqual(len(self.engine.FEATURES), 13)
        self.assertTrue(all(len(x[2]) == 13 and all(math.isfinite(v) for v in x[2]) for x in self.prepared))

    def test_source_hash_canonical_line_endings(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "source.py"
            original = b"print(1)\n"
            path.write_bytes(original)
            pin = evidence.digest(path)
            path.write_bytes(original.replace(b"\n", b"\r\n"))
            self.assertEqual(evidence.digest(path), pin)
            path.write_bytes(b"print(2)\r\n")
            self.assertNotEqual(evidence.digest(path), pin)
        with patch.object(evidence, "digest", return_value="0" * 64):
            with self.assertRaisesRegex(ValueError, "Registered model artifact mismatch"):
                evidence.load_registered_engine()

    def test_rank_and_model_fit(self):
        self.assertEqual(self.report["training_profiles"], 36)
        self.assertEqual(self.report["holdout_profiles"], 24)
        self.assertTrue(self.report["m8_fit_predict_smoke"])
        self.assertEqual(self.report["log_metrics"], {
            "inferences": 96, "candidates_total": 960, "mean_candidates": 10.0, "quality_alerts": 0,
        })
        for role in self.report["metrics"].values():
            self.assertEqual(role["queries"], 8)
            self.assertTrue(0 <= role["overlap_m4_weight_effect"] < 1)

    def test_invalid_weights_controlled(self):
        reference = next(key for key, _, _ in self.prepared if key[2] not in self.engine.TRAIN)
        with self.assertRaises(ValueError):
            self.engine.rank(self.prepared, reference, "M4", [0] * 13)
        with self.assertRaises(ValueError):
            self.engine.rank(self.prepared, reference, "M4", [1] * 12)

    def test_invalid_identity_controlled(self):
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            self.engine.prepare(self.rows + [self.rows[0]])

    def test_log_threshold(self):
        ok = evidence.quality_event("M2", "synthetic", 10)
        alert = evidence.quality_event("M2", "synthetic", 9)
        self.assertEqual(ok["level"], "INFO")
        self.assertEqual(alert["level"], "ERROR")
        self.assertEqual(alert["event"], "quality_alert")
        self.assertEqual(evidence.summarize_logs([ok, alert]), {
            "inferences": 2, "candidates_total": 19, "mean_candidates": 9.5, "quality_alerts": 1,
        })

    def test_batch_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(sys, "argv", ["evaluate_demo.py", "--out", folder]), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(evidence.main(), 0)
            report = json.loads((Path(folder) / "report.json").read_text(encoding="utf-8"))
            events = [json.loads(line) for line in (Path(folder) / "inference.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(report, self.report)
            self.assertEqual(evidence.summarize_logs(events), report["log_metrics"])

    def test_alert_written_and_command_fails(self):
        event = evidence.quality_event("M2", "synthetic", 9)
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(sys, "argv", ["evaluate_demo.py", "--out", folder]), patch.object(
                evidence, "evaluate", side_effect=evidence.RankingQualityError(event)
            ), self.assertLogs("smartscout-evidence", level="ERROR"):
                self.assertEqual(evidence.main(), 1)
            self.assertFalse((Path(folder) / "report.json").exists())
            self.assertEqual(json.loads((Path(folder) / "inference.jsonl").read_text()), event)

    def test_notebook_recorded_cell_outputs(self):
        notebook = json.loads((evidence.ROOT / "notebooks" / "01_scouting_evidence.ipynb").read_text(encoding="utf-8"))
        namespace = {"__name__": "__notebook__", "evidence": evidence}
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                stream = io.StringIO()
                with contextlib.redirect_stdout(stream):
                    exec(compile("".join(cell["source"]), "<notebook-cell>", "exec"), namespace)
                expected = "".join("".join(output["text"]) for output in cell["outputs"] if output["output_type"] == "stream")
                self.assertEqual(stream.getvalue(), expected)


if __name__ == "__main__":
    unittest.main()
