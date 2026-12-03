import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location("sdlc_upgrade", Path(__file__).resolve().parents[1] / "sdlc_upgrade.py")
upgrade = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(upgrade)
onboarding = upgrade.onboarding

WORK = "docs/sdlc-records/product/feature-a/attempts/20260101T000000Z-1/attempt.json"
AGENT = ".github/agents/x.agent.md"


class UpgradeFixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"])
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "repo"
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        for master in onboarding.MASTERS:
            self.write(master, "master")
        self.write(onboarding.CONFIG_PATH, json.dumps({
            "config_version": 1, "project": {"name": "Demo", "repository": "owner/demo", "local_state_namespace": "Demo"}}))
        self.release("1.0.0", "agent v1")

    def write(self, relative, content, root=None):
        path = (root or self.root) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def release(self, version, agent, root=None, upgrade_from="1.0.0"):
        root = root or self.root
        self.write(AGENT, agent, root)
        changelog = "".join(f"## [{v}]\n\n- Class: MINOR\n- Upgrade from: {upgrade_from}\n- Breaking changes: none\n\n"
                            for v in ("1.0.0", "1.1.0") if v <= version)
        self.write(onboarding.CHANGELOG_PATH, changelog, root)
        self.write(onboarding.MANIFEST_PATH, json.dumps(onboarding.build_manifest(root, version)), root)
        if root == self.root:
            self.commit(f"release {version}")

    def commit(self, message):
        subprocess.run(["git", "-C", str(self.root), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", message], check=True)

    def attempt(self, payload):
        self.write(WORK, json.dumps({"schema_version": "sdlc-evidence/1", "record_type": "attempt", "work_id": "feature-a",
                                     "record_identity": "20260101T000000Z-1", "attempt_id": "20260101T000000Z-1",
                                     "process": "Implementation", "created_at_utc": "2026-01-01T00:00:00Z",
                                     "inputs": [], "records": {}, "payload": {"stage_start": {}, **payload}}))
        self.commit("attempt")


class PinTests(UpgradeFixture):
    def test_pinned_work_id_keeps_its_definitions_after_upgrade(self):
        self.attempt({"framework": upgrade.current_pin(self.root)})
        self.release("1.1.0", "agent v2")
        pin, raw = upgrade.show(self.root, "feature-a", AGENT)
        self.assertEqual((pin["source"], pin["version"], raw), ("RECORDED", "1.0.0", b"agent v1"))

    def test_pin_is_derived_for_records_without_one_and_tampering_stops(self):
        self.attempt({})
        self.release("1.1.0", "agent v2")
        self.assertEqual(upgrade.pinned(self.root, "feature-a")[ "version"], "1.0.0")
        self.attempt({"framework": {**upgrade.current_pin(self.root), "manifest_sha256": "0" * 64}})
        with self.assertRaises(upgrade.PinError):
            upgrade.show(self.root, "feature-a", AGENT)

    def test_invalid_context_fields_are_reported(self):
        errors = upgrade.evidence.context_errors({"framework": {"version": "2.4"}, "execution_profile": "FAST"})
        self.assertEqual(len(errors), 2)


class PlanTests(UpgradeFixture):
    def candidate(self, upgrade_from="1.0.0"):
        root = Path(self.temporary.name) / "candidate"
        for path in onboarding.MASTERS + (onboarding.CONFIG_PATH,):
            self.write(path, (self.root / path).read_text(encoding="utf-8"), root)
        self.release("1.1.0", "agent v2", root, upgrade_from)
        return root

    def test_plan_lists_changes_conflicts_and_keeps_pins(self):
        self.attempt({"framework": upgrade.current_pin(self.root)})
        self.write(AGENT, "locally edited")
        result = upgrade.plan(self.root, self.candidate())
        self.assertEqual(result["verdict"], "PLAN READY FOR HUMAN DECISION")
        self.assertIn(AGENT, result["files"]["changed"])
        self.assertEqual(result["conflicts_needing_human_decision"], [AGENT])
        self.assertEqual(result["work_ids_keep_their_pin"][0]["pinned_version"], "1.0.0")
        self.assertEqual(result["config_pin"]["proposed"]["version"], "1.1.0")

    def test_plan_blocks_unsupported_direct_upgrade_and_schemas(self):
        self.write("docs/sdlc-records/product/feature-b/attempts/x/attempt.json", json.dumps({"schema_version": "sdlc-evidence/9"}))
        result = upgrade.plan(self.root, self.candidate(upgrade_from="1.0.5"))
        self.assertEqual(result["verdict"], "BLOCKED")
        self.assertEqual(len(result["blockers"]), 2)


if __name__ == "__main__":
    unittest.main()
