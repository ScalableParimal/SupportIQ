import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location(
    "sdlc_onboarding", Path(__file__).resolve().parents[1] / "sdlc_onboarding.py"
)
onboarding = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(onboarding)


class OnboardingFixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"])
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin", "https://github.com/owner/demo.git"], check=True)
        for master in onboarding.MASTERS:
            self.write(master, "master")
        self.write(".github/agents/x.agent.md", "agent")
        self.write("package.json", "{}")
        self.write(onboarding.CHANGELOG_PATH, "# Changelog\n\n## [1.0.0] - 2026-01-01\n\n- Class: MAJOR\n- Upgrade from: 1.0.0\n- Breaking changes: none\n")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def write_config(self):
        self.write(onboarding.CONFIG_PATH, json.dumps({
            "config_version": 1,
            "project": {"name": "Demo", "repository": "owner/demo", "local_state_namespace": "Demo"},
        }))

    def result(self, work, process, outcome, text=""):
        self.write(f"{onboarding.PRODUCT_ROOT}/{work}/attempts/a1/result.json",
                   json.dumps({"process": process, "outcome": outcome, "payload": {"phase": text}}))

    def decision(self, work, gate_type):
        self.write(f"{onboarding.GOVERNANCE_ROOT}/{work}/human-gates/g1/decisions/d1.json",
                   json.dumps({"payload": {"gate_type": gate_type, "decision": "YES"}}))


class ManifestTests(OnboardingFixture):
    def test_manifest_detects_changed_missing_and_unlisted_framework_files(self):
        manifest = onboarding.build_manifest(self.root, "1.0.0")
        self.assertIn(".github/agents/x.agent.md", [f["path"] for f in manifest["files"]])
        self.assertNotIn("package.json", [f["path"] for f in manifest["files"]])
        self.write(onboarding.MANIFEST_PATH, json.dumps(manifest))
        files = onboarding.listed_files(self.root)
        self.assertTrue(onboarding.manifest_check(self.root, files)["valid"])
        self.write(".github/agents/x.agent.md", "edited")
        self.write(".github/agents/y.agent.md", "new")
        (self.root / onboarding.MASTERS[0]).unlink()
        check = onboarding.manifest_check(self.root, onboarding.listed_files(self.root))
        self.assertFalse(check["valid"])
        self.assertEqual(check["changed"], [".github/agents/x.agent.md"])
        self.assertEqual(check["unlisted"], [".github/agents/y.agent.md"])
        self.assertEqual(check["missing"], [onboarding.MASTERS[0]])

    def test_release_needs_changelog_entry_and_records_compatibility(self):
        with self.assertRaises(onboarding.ReleaseError):
            onboarding.build_manifest(self.root, "1.1.0")
        compatibility = onboarding.build_manifest(self.root, "1.0.0")["compatibility"]
        self.assertEqual((compatibility["class"], compatibility["upgrade_from"], compatibility["breaking_changes"]), ("MAJOR", "1.0.0", []))

    def test_framework_pin_is_compared_with_installed_manifest(self):
        self.write(onboarding.MANIFEST_PATH, json.dumps(onboarding.build_manifest(self.root, "1.0.0")))
        self.write(onboarding.CONFIG_PATH, json.dumps(onboarding.propose_config(self.root)))
        self.assertEqual(onboarding.discover(self.root)["framework"]["pin"]["state"], "MATCHES INSTALLED")
        self.write(".github/agents/x.agent.md", "edited")
        self.write(onboarding.MANIFEST_PATH, json.dumps(onboarding.build_manifest(self.root, "1.0.0")))
        self.assertEqual(onboarding.discover(self.root)["framework"]["pin"]["state"], "DIFFERS FROM INSTALLED")


class AssessmentTests(OnboardingFixture):
    def status(self, assessment):
        return {gate["id"]: gate["status"] for gate in assessment["gates"]}

    def install(self):
        self.write_config()
        self.write(onboarding.MANIFEST_PATH, json.dumps(onboarding.build_manifest(self.root, "1.0.0")))

    def test_profile_reports_origin_stack_and_config_match(self):
        self.write_config()
        profile = onboarding.discover(self.root)
        self.assertEqual(profile["repository"]["id"], "owner/demo")
        self.assertIn("Node.js", profile["project"]["stacks"])
        self.assertTrue(profile["config"]["matches_origin"])

    def test_fresh_repository_stops_at_bootstrap_and_later_gates_wait(self):
        self.install()
        assessment = onboarding.assess(self.root)
        status = self.status(assessment)
        self.assertEqual(assessment["current_gate"], "G3")
        self.assertEqual(assessment["outcome"], "HUMAN DECISION PENDING")
        self.assertEqual(status["G2"], onboarding.EVIDENCE)
        self.assertTrue(all(status[g] == onboarding.WAITING for g in ("G4", "G7", "G10")))
        self.assertIn("ONE-TIME FIRST-USE BOOTSTRAP", onboarding.report(self.root))

    def test_non_consistent_audit_routes_to_remediation(self):
        self.install()
        self.write(f"{onboarding.GOVERNANCE_ROOT}/w/attempts/a1/result.json",
                   json.dumps({"process": "Governance Audit", "outcome": "INCONSISTENT"}))
        assessment = onboarding.assess(self.root)
        self.assertEqual(assessment["current_gate"], "G4")
        self.assertEqual(assessment["gates"][3]["agent"], "SDLC Governance Remediation")

    def test_complete_evidence_chain_reports_onboarding_complete(self):
        self.install()
        self.write(f"{onboarding.GOVERNANCE_ROOT}/w/attempts/a1/result.json",
                   json.dumps({"process": "Governance Audit", "outcome": "CONSISTENT"}))
        self.decision("b", "MASTER BASELINE ADOPTION")
        self.decision("r", "PRODUCT ROOT ADOPTION")
        self.decision("p", "PORTABILITY BLOCKER DISPOSITION")
        self.result("pa", "SDLC Portability Assessment", "ASSESSED")
        self.result("rb", "Repository Baseline Setup", "APPLIED", "PHASE-1")
        self.result("pi", "Project Instructions Setup", "PENDING HUMAN APPROVAL", "PHASE-1")
        self.assertEqual(onboarding.assess(self.root)["current_gate"], "G10")
        self.result("pi", "Project Instructions Setup", "INSTRUCTIONS APPLIED", "PHASE-1")
        self.assertEqual(onboarding.assess(self.root)["outcome"], "ONBOARDING COMPLETE")


if __name__ == "__main__":
    unittest.main()
