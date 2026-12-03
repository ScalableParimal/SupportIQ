import importlib.util
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location("sdlc_metrics", Path(__file__).resolve().parents[1] / "sdlc_metrics.py")
metrics = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(metrics)
REPOSITORY = Path(__file__).resolve().parents[2]


class MetricsFixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"])
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(REPOSITORY / "docs/ai/policy", self.root / "docs/ai/policy")

    def record(self, root, work_id, attempt, name, record_type, process, created, payload):
        path = self.root / f"docs/sdlc-records/{root}/{work_id}/attempts/{attempt}/{name}"
        if record_type.startswith("gate"):
            path = self.root / f"docs/sdlc-records/{root}/{work_id}/human-gates/{attempt}/{name}"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"schema_version": "sdlc-evidence/1", "record_type": record_type, "record_identity": attempt,
                                    "attempt_id": attempt, "work_id": work_id, "process": process, "created_at_utc": created,
                                    "inputs": [], "records": {}, "payload": payload}), encoding="utf-8")


class ProductMetricsTests(MetricsFixture):
    def test_rework_findings_and_context_are_counted_without_people(self):
        self.record("product", "feature-a", "a1", "attempt.json", "attempt", "Implementation", "2026-01-01T00:00:00Z",
                    {"stage_start": {"source": "alice"}, "execution_profile": "STREAMLINED"})
        self.record("product", "feature-a", "a2", "attempt.json", "attempt", "Implementation", "2026-01-01T06:00:00Z", {"stage_start": {}})
        self.record("product", "feature-a", "a2", "evidence.json", "evidence", "Implementation Review", "2026-01-01T07:00:00Z",
                    {"findings": [{"severity": "high"}]})
        self.record("product", "feature-a", "g1", "decisions/d.json", "gate-decision", "Implementation", "2026-01-01T08:00:00Z",
                    {"decision": "YES", "attributable_source": "bob"})
        result = metrics.product(self.root)
        work = result["work_ids"]["feature-a"]
        self.assertEqual((work["elapsed_hours"], work["rework_by_process"], work["findings_by_severity"]),
                         (8.0, {"Implementation": 1}, {"HIGH": 1}))
        self.assertEqual(result["summary"]["by_context"], {"execution_profile": {"STREAMLINED": 1}})
        self.assertEqual(result["summary"]["gate_decisions"], {"YES": 1})
        self.assertNotIn("alice", json.dumps(result))
        self.assertNotIn("bob", json.dumps(result))


class FeedbackTests(MetricsFixture):
    def test_proposal_is_triaged_by_tier_and_kept_out_of_amendment_analytics(self):
        self.record("governance", "fip-shorter-checkpoints", "p1", "evidence-proposal.json", "evidence", "Framework Improvement Feedback",
                    "2026-01-02T00:00:00Z", {"kind": metrics.evidence.PROPOSAL_KIND, "summary": "Shorter checkpoints",
                                             "affected_paths": ["docs/ai/guidelines/IMPLEMENTATION_GUIDELINE.md"], "source": "observation"})
        self.assertEqual(metrics.proposals(self.root)[0]["triage"], "PENDING")
        result = metrics.triage(self.root, "fip-shorter-checkpoints")
        self.assertEqual((result["proposed_tier"], result["minimum_version_class"], result["blocks_product_work"]), ("T1", "MINOR", False))
        self.assertEqual(metrics.amendments(self.root)["work_ids"], {})
        self.record("governance", "fip-shorter-checkpoints", "g1", "decisions/d.json", "gate-decision", "Framework Improvement Feedback",
                    "2026-01-03T00:00:00Z", {"gate_type": metrics.TRIAGE_TYPE, "decision": "YES", "triage_decision": "DEFER"})
        self.assertEqual(metrics.proposals(self.root)[0]["triage"], "DEFER")


if __name__ == "__main__":
    unittest.main()
