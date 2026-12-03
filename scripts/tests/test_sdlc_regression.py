import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location("sdlc_regression", Path(__file__).resolve().parents[1] / "sdlc_regression.py")
regression = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(regression)
onboarding = regression.onboarding
REPOSITORY = Path(__file__).resolve().parents[2]


class RepositoryRegression(unittest.TestCase):
    def test_shipped_policy_floor_and_compatibility_fixtures_pass(self):
        loaded = regression.policy_tool.load(REPOSITORY)
        for result in (regression.policy(REPOSITORY)[0], regression.floor_controls(REPOSITORY, loaded),
                       regression.compatibility_fixtures(REPOSITORY), regression.agent_skills(REPOSITORY),
                       regression.direct_edit_route(REPOSITORY)):
            self.assertEqual(result["problems"], [], result["check"])


class FixtureRegression(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"])
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_release_drift_and_broken_references_fail(self):
        self.write(onboarding.CHANGELOG_PATH, "## [1.1.0]\n\n- Class: MINOR\n- Upgrade from: 1.0.0\n\n## [1.0.0]\n\n- Class: MAJOR\n- Upgrade from: 1.0.0\n")
        self.write(".github/agents/a.agent.md", "Use the `missing-skill` Skill.")
        self.write(onboarding.MANIFEST_PATH, json.dumps(onboarding.build_manifest(self.root, "1.0.0")))
        manifest = regression.manifest_and_changelog(self.root)
        self.assertIn("newest changelog entry 1.1.0 is not the manifest version 1.0.0", manifest["problems"])
        self.assertEqual(regression.agent_skills(self.root)["problems"], ["a.agent.md: .github/skills/missing-skill/SKILL.md not found"])
        self.write("docs/ai/guidelines/G.md", "See `docs/ai/guidelines/NOPE.md` and `docs/sdlc-records/x/y.json`.")
        self.assertEqual(regression.references(self.root)["problems"], ["docs/ai/guidelines/G.md: `docs/ai/guidelines/NOPE.md` does not resolve"])

    def test_incompatible_fixture_fails(self):
        self.write(f"{regression.FIXTURES}/project-config-1/bad.json", json.dumps({"config_version": 2}))
        self.assertEqual(regression.compatibility_fixtures(self.root)["status"], regression.FAIL)

    def test_direct_edit_route_detects_missing_artifact_and_audit_criteria(self):
        for path, markers in regression.DIRECT_EDIT_MARKERS.items():
            self.write(path, "\n".join(markers))
        self.assertEqual(regression.direct_edit_route(self.root)["status"], regression.PASS)
        self.write(regression.AUDIT_SKILL, "## 4.1 Complete Audit after DIRECT_EDIT")
        (self.root / ".github/instructions/framework-maintenance.instructions.md").unlink()
        problems = regression.direct_edit_route(self.root)["problems"]
        self.assertIn(f"{regression.AUDIT_SKILL}: missing 'DIRECT_EDIT is never eligible for scoped mode'", problems)
        self.assertIn(".github/instructions/framework-maintenance.instructions.md is missing", problems)


if __name__ == "__main__":
    unittest.main()
