import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location(
    "governance_records", Path(__file__).resolve().parents[1] / "governance_records.py"
)
records = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(records)


class ParsingTests(unittest.TestCase):
    def test_duplicate_keys_and_nonfinite_numbers_are_rejected(self):
        for raw in (b'{"work_id":"a","work_id":"b"}', b'{"value":NaN}'):
            with self.subTest(raw=raw), self.assertRaises(records.Invalid):
                records.load(raw)

    def test_gate_identity_is_a_real_utc_timestamp_and_uuid(self):
        records.invocation_id("20261201T170812Z-4cfd84bb-7b8a-4800-b843-c1b42061a242")
        for value in ("20261399T999999Z-4cfd84bb-7b8a-4800-b843-c1b42061a242", "start", "../decision"):
            with self.subTest(value=value), self.assertRaises((records.Invalid, ValueError)):
                records.invocation_id(value)

    def test_clean_audit_requires_all_mechanisms_and_zero_counts(self):
        payload = {
            "core": {"expected": 52, "found": 52, "assessed": 52},
            "counts": {key: 0 for key in records.COUNTS},
            "groups": {
                key: {"expected": 1, "present": 1, "assessed": 1, "result": "PASS", "source_evidence": ["fixture-bound elsewhere"]}
                for key in records.GROUPS
            },
        }
        records.audit_clean({"payload": payload})
        payload["counts"]["low"] = 1
        with self.assertRaises(records.Invalid):
            records.audit_clean({"payload": payload})
        payload["counts"]["low"] = 0
        payload["groups"].pop("Repository Baseline Setup")
        with self.assertRaises(records.Invalid):
            records.audit_clean({"payload": payload})


class ProjectConfigTests(unittest.TestCase):
    def write_config(self, root, config):
        path = Path(root) / "docs" / "ai" / "config"
        path.mkdir(parents=True)
        (path / "sdlc-project.json").write_text(json.dumps(config), encoding="utf-8")

    def valid(self):
        return {
            "config_version": 1,
            "project": {"name": "Demo", "repository": "owner/demo", "local_state_namespace": "Demo"},
        }

    def test_repository_identity_comes_from_project_config(self):
        with tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"]) as root:
            environments = [{"name": "staging", "kind": "non-production"}, {"name": "prod", "kind": "production"}]
            self.write_config(root, {**self.valid(), "environments": environments})
            self.assertEqual(records.project_config(root)["project"]["repository"], "owner/demo")
            self.assertEqual(records.project_config(root)["environments"], environments)

    def test_missing_template_or_malformed_config_is_rejected(self):
        broken = (
            None,
            {**self.valid(), "config_version": 2},
            {**self.valid(), "project": {"name": "<ProductName>", "repository": "owner/demo", "local_state_namespace": "Demo"}},
            {**self.valid(), "project": {"name": "Demo", "repository": "demo", "local_state_namespace": "Demo"}},
            {**self.valid(), "project": {"name": "Demo", "repository": "owner/demo", "local_state_namespace": "..\\x"}},
            {**self.valid(), "environments": [{"name": "prod", "kind": "live"}]},
            {**self.valid(), "environments": [{"name": "dev", "kind": "non-production"}, {"name": "dev", "kind": "production"}]},
        )
        for config in broken:
            with self.subTest(config=config), tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"]) as root:
                if config is not None:
                    self.write_config(root, config)
                with self.assertRaises(records.Invalid):
                    records.project_config(root)


@unittest.skipUnless(os.name == "nt", "Initial supported platform is Windows")
class PathAndReferenceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"])
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def write_json(self, name, record):
        path = self.root / name
        raw = json.dumps(record).encode()
        path.write_bytes(raw)
        return {"path": name, "identity": record["record_identity"], "sha256": records.digest(raw), "work_id": "work"}

    def test_escape_and_windows_special_paths_are_rejected(self):
        for value in ("..\\outside", "C:\\outside", "stream:alternate", "CON.json", "folder.\\record", "folder/record"):
            with self.subTest(value=value), self.assertRaises(records.Invalid):
                records.safe_path(self.root, value)
        self.assertEqual(records.safe_path(self.root, "own\\record.json"), self.root / "own" / "record.json")

    def test_reference_hash_and_identity_are_both_checked(self):
        ref = self.write_json("record.json", {"record_identity": "record-1"})
        self.assertEqual(records.reference(self.root, ref)["record_identity"], "record-1")
        ref["identity"] = "wrong"
        with self.assertRaises(records.Invalid):
            records.reference(self.root, ref)
        ref["identity"] = "record-1"
        (self.root / "record.json").write_bytes(b"changed")
        with self.assertRaises(records.Invalid):
            records.reference(self.root, ref)

    def test_all_target_bases_are_checked_without_any_write(self):
        path = self.root / "target.md"
        path.write_bytes(b"base")
        targets = [
            {"path": "target.md", "base_sha256": records.digest(b"base")},
            {"path": "new.md", "base_sha256": None},
        ]
        records.target_set(self.root, targets, "base_sha256")
        targets[0]["base_sha256"] = records.digest(b"different")
        with self.assertRaises(records.Invalid):
            records.target_set(self.root, targets, "base_sha256")
        self.assertEqual(path.read_bytes(), b"base")
        self.assertFalse((self.root / "new.md").exists())

    def test_nonresult_or_unsuccessful_predecessor_cannot_unlock_review(self):
        previous = {
            "record_identity": "previous", "record_type": "result", "work_id": "work",
            "process": records.VERIFICATION, "status": "COMPLETED", "outcome": "PASS",
        }
        ref = self.write_json("previous.json", previous)
        current = {"work_id": "work", "records": {"verification": ref}}
        records.predecessor(self.root, current, "verification", records.VERIFICATION, {"PASS"})
        previous["outcome"] = "FINDINGS"
        current["records"]["verification"] = self.write_json("previous.json", previous)
        with self.assertRaises(records.Invalid):
            records.predecessor(self.root, current, "verification", records.VERIFICATION, {"PASS"})
        previous["outcome"] = "PASS"
        previous["record_type"] = "evidence"
        current["records"]["verification"] = self.write_json("previous.json", previous)
        with self.assertRaises(records.Invalid):
            records.predecessor(self.root, current, "verification", records.VERIFICATION, {"PASS"})

    def test_direct_edit_audit_requires_independence_and_actual_request(self):
        (self.root / "editor.md").write_bytes(b"editor definition")
        record = {
            "process": records.AUDIT, "subject_type": "FINDING",
            "creator": {"definition": {"path": "auditor.md"}},
            "payload": {
                "route": "standalone", "framework_change_route": "DIRECT_EDIT",
                "direct_edit_request": {"source": "actual human request", "scope": "framework definitions only"},
                "direct_editor": {"path": "editor.md", "sha256": records.digest(b"editor definition")},
            },
        }
        records.check_stage(self.root, record, True)
        record["creator"]["definition"]["path"] = "editor.md"
        with self.assertRaises(records.Invalid):
            records.check_stage(self.root, record, True)
        record["creator"]["definition"]["path"] = "auditor.md"
        record["payload"]["route"] = "post-amendment"
        with self.assertRaises(records.Invalid):
            records.check_stage(self.root, record, True)
        record["payload"]["route"] = "standalone"
        record["payload"]["direct_edit_request"]["source"] = ""
        with self.assertRaises(records.Invalid):
            records.check_stage(self.root, record, True)

    def test_native_chain_cannot_mix_independent_passing_results(self):
        previous = {"schema_version": records.VERSION, "records": {"application": {"identity": "a1"}}}
        current = {"records": {"application": {"identity": "a2"}}}
        with self.assertRaises(records.Invalid):
            records.same_chain(previous, current, ("application",))

    def test_publisher_does_not_overwrite_existing_final(self):
        own = self.root / "own"
        own.mkdir()
        draft = own / "evidence.partial"
        final = own / "evidence.json"
        record = {"record_type": "evidence", "record_identity": "fixture"}
        raw = json.dumps(record).encode()
        draft.write_bytes(raw)
        with patch.object(records, "validate", return_value=None):
            records.publish(self.root, draft, record, "own")
            draft.write_bytes(raw)
            with self.assertRaises(records.Invalid):
                records.publish(self.root, draft, record, "own")
        self.assertEqual(final.read_bytes(), raw)
        self.assertEqual(draft.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
