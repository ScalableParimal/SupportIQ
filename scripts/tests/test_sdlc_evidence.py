import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location("sdlc_evidence", Path(__file__).resolve().parents[1] / "sdlc_evidence.py")
evidence = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evidence)

ATTEMPT = "20261202T100000Z-0b0c7d0e-3f43-4d8a-9a52-6e3c3a8f1b11"
LATER = "20261202T110000Z-6f1f3c55-2a7b-4c3e-8d1a-0c0e2f9b7a22"


class EvidenceFixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"])
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.write("src/app.py", "print('v1')\n")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
        return relative

    def sha(self, relative):
        return hashlib.sha256((self.root / relative).read_bytes()).hexdigest()

    def ref(self, work, relative, identity="id"):
        return {"work_id": work, "path": relative, "identity": identity, "sha256": self.sha(relative)}

    def attempt_dir(self, work, attempt=ATTEMPT):
        return f"docs/sdlc-records/product/{work}/attempts/{attempt}"

    def record(self, work, record_type, attempt=ATTEMPT, payload=None, refs=None, inputs=None):
        return {"schema_version": "sdlc-evidence/1", "record_type": record_type, "record_identity": attempt + "-" + record_type,
                "work_id": work, "attempt_id": attempt, "process": "Implementation Verification",
                "created_at_utc": "2026-12-02T10:00:00Z",
                "inputs": inputs if inputs is not None else [{"path": "src/app.py", "present": True, "sha256": self.sha("src/app.py")}],
                "records": refs or {}, "payload": payload or {}}

    def result(self, work, attempt=ATTEMPT, findings=(), refs=None, outcome="VERIFIED", next_action="Implementation Review"):
        folder = self.attempt_dir(work, attempt)
        report = self.write(f"{folder}/report.md", f"report {attempt}")
        payload = {"status": "COMPLETED", "outcome": outcome, "unresolved": [], "next_permitted_action": next_action, "findings": list(findings)}
        return self.write(f"{folder}/result.json", self.record(work, "result", attempt, payload, {"report": self.ref(work, report), **(refs or {})}))

    def view(self):
        return evidence.analyse(self.root)

    def currency(self, relative):
        return next(e for e in self.view()["records"] if e["path"] == relative)["currency"]


class ValidationTests(EvidenceFixture):
    def test_valid_result_passes_and_missing_fields_are_reported(self):
        path = self.result("feature-a")
        self.assertEqual(evidence.validate(self.root, path), [])
        broken = self.record("feature-a", "result", payload={"status": "DONE"})
        bad = self.write(f"{self.attempt_dir('feature-a')}/result.json", broken)
        errors = evidence.validate(self.root, bad)
        self.assertTrue(any("payload.status" in e for e in errors))
        self.assertTrue(any("records.report" in e for e in errors))

    def test_inherited_evidence_must_still_be_current(self):
        earlier = self.result("feature-a")
        later = self.attempt_dir("feature-a", LATER)
        draft = self.write(f"{later}/evidence.json", self.record("feature-a", "evidence", LATER, refs={"inherited_verification": self.ref("feature-a", earlier)}))
        self.assertEqual(evidence.validate(self.root, draft), [])
        self.write("src/app.py", "print('v2')\n")
        self.assertTrue(any("must be CURRENT (is STALE)" in e for e in evidence.validate(self.root, draft)))

    def test_cli_returns_2_for_invalid_record(self):
        bad = self.write(f"{self.attempt_dir('feature-a')}/result.json", {"schema_version": "sdlc-evidence/1"})
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(evidence.main(["--repository", str(self.root), "validate", bad]), 2)


class CurrencyTests(EvidenceFixture):
    def test_current_then_stale_when_input_changes(self):
        path = self.result("feature-a")
        self.assertEqual(self.currency(path), evidence.CURRENT)
        self.write("src/app.py", "print('v2')\n")
        entry = next(e for e in self.view()["records"] if e["path"] == path)
        self.assertEqual((entry["currency"], entry["changed"]), (evidence.STALE, ["src/app.py"]))

    def test_explicit_supersession_and_historical_records(self):
        first = self.result("feature-a")
        self.result("feature-a", LATER, refs={"supersedes": self.ref("feature-a", first)})
        self.assertEqual(self.currency(first), evidence.SUPERSEDED)
        legacy = self.write("docs/sdlc-records/product/old-work/attempts/a/result.json", {"outcome": "VERIFIED"})
        self.assertEqual(self.currency(legacy), evidence.UNVERIFIABLE)


class ResumeTests(EvidenceFixture):
    def test_resume_reports_incomplete_attempt_and_open_gate_before_next_step(self):
        self.result("feature-a")
        later = self.attempt_dir("feature-a", LATER)
        self.write(f"{later}/attempt.json", self.record("feature-a", "attempt", LATER))
        self.write(f"{later}/checkpoint-001.json", self.record("feature-a", "checkpoint", LATER, {"sequence": "001", "last_safe_boundary": "tests run", "unfinished_work": "report"}))
        self.write("docs/sdlc-records/product/feature-a/human-gates/g1/request.json", {"payload": {"gate_type": "HUMAN ACCEPTANCE"}})
        resume = evidence.resume_view(self.view(), "feature-a")
        self.assertIn("Reconcile incomplete attempt", resume["next_actions"][0])
        self.assertIn("tests run", resume["next_actions"][0])
        self.assertTrue(any("HUMAN ACCEPTANCE" in a for a in resume["next_actions"]))

    def test_clean_work_reuses_recorded_next_action_and_status_summarizes(self):
        self.result("feature-a")
        resume = evidence.resume_view(self.view(), "feature-a")
        self.assertEqual(len(resume["next_actions"]), 1)
        self.assertIn("Implementation Review", resume["next_actions"][0])
        status = evidence.status_view(self.view())
        self.assertEqual(status["work_items"][0]["results"], {evidence.CURRENT: 1})


class DuplicateTests(EvidenceFixture):
    def finding(self, finding_id, statement, subject="src/app.py"):
        return {"finding_id": finding_id, "subject_path": subject, "category": "defect", "severity": "High", "statement": statement}

    def test_exact_and_possible_duplicates_across_reports(self):
        self.result("feature-a", findings=[self.finding("F-1", "Missing tenant check in handler."), self.finding("F-2", "Unrelated", "src/other.py")])
        self.result("feature-b", findings=[self.finding("V-7", "missing  TENANT check in handler"),
                                           self.finding("V-8", "Missing tenant checks in the handler")])
        groups = {g["kind"]: g for g in self.view()["duplicates"]}
        self.assertEqual({f["finding_id"] for f in groups["EXACT"]["findings"]}, {"F-1", "V-7"})
        self.assertIn("V-8", {f["finding_id"] for f in groups["POSSIBLE"]["findings"]})
        self.assertNotIn("F-2", {f["finding_id"] for g in groups.values() for f in g["findings"]})


if __name__ == "__main__":
    unittest.main()
