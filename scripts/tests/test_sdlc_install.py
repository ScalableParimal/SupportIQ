import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location("sdlc_install", Path(__file__).resolve().parents[1] / "sdlc_install.py")
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)
onboarding = installer.onboarding
REPOSITORY = Path(__file__).resolve().parents[2]


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ["SDLC_GOVERNANCE_TEST_ROOT"])
        self.addCleanup(self.temporary.cleanup)
        self.source = Path(self.temporary.name) / "framework"
        self.target = Path(self.temporary.name) / "product"
        for root, name in ((self.source, "framework"), (self.target, "product")):
            root.mkdir()
            self.git(root, "init", "-q")
            self.git(root, "config", "core.autocrlf", "false")
            self.git(root, "config", "user.name", "Fixture")
            self.git(root, "config", "user.email", "fixture@example.invalid")
            self.git(root, "remote", "add", "origin", f"https://github.com/owner/{name}.git")
        self.write(self.target, "src/product.txt", "product")
        self.write(self.target, ".github/copilot-instructions.md", "product instructions")
        self.write(self.target, ".github/agents/product.agent.md", "Use `product-skill` Skill.")
        self.write(self.target, "scripts/tests/test_product.py", "product test")
        self.write(self.target, "docs/sdlc-records/product/old/result.json", '{"kind":"product"}')
        self.git(self.target, "add", ".")
        self.git(self.target, "commit", "-qm", "Initial product")
        for name in onboarding.MASTERS:
            self.write(self.source, name, "master")
        for name in (".github/agents/repository-onboarding.agent.md", ".github/skills/repository-onboarding/SKILL.md",
                     "scripts/sdlc_onboarding.py", "scripts/governance_records.py"):
            self.write(self.source, name, "framework")
        self.write(self.source, onboarding.CHANGELOG_PATH,
                   "## [3.1.0]\n\n- Class: MINOR\n- Upgrade from: 3.0.0\n- Breaking changes: none\n")
        self.refresh_manifest()

    def git(self, root, *args):
        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout

    def write(self, root, name, content):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def refresh_manifest(self):
        self.write(self.source, onboarding.MANIFEST_PATH, json.dumps(onboarding.build_manifest(self.source, "3.1.0")))

    def install(self):
        plan = installer.reviewed_plan(self.source, self.target)
        return installer.apply(self.source, self.target, plan["approval_sha256"])

    def test_install_preserves_product_and_is_repeatable_without_adoption(self):
        original = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file() and ".git" not in p.parts}
        before_head = self.git(self.target, "rev-parse", "HEAD")
        plan = installer.reviewed_plan(self.source, self.target)
        self.assertFalse((self.target / onboarding.CONFIG_PATH).exists())
        self.assertIn('"repository": "owner/product"', plan["configuration"]["exact_utf8"])
        self.assertNotIn('"framework":', plan["configuration"]["exact_utf8"])
        result = installer.apply(self.source, self.target, plan["approval_sha256"])
        self.assertEqual(result["status"], "INSTALLED - ONBOARDING PENDING")
        for path, raw in original.items():
            self.assertEqual(path.read_bytes(), raw)
        self.assertEqual(self.git(self.target, "rev-parse", "HEAD"), before_head)
        check = onboarding.manifest_check(self.target, onboarding.listed_files(self.target))
        self.assertTrue(check["valid"], check)
        self.assertEqual(self.install()["created"], [])
        receipt = self.target / onboarding.INSTALLATION_PATH
        self.write(self.target, onboarding.INSTALLATION_PATH, json.dumps(onboarding.installation_metadata(self.target)))
        original_receipt = receipt.read_bytes()
        self.assertEqual(self.install()["created"], [])
        self.assertEqual(receipt.read_bytes(), original_receipt)
        self.assertEqual(onboarding.assess(self.target)["current_gate"], "G3")
        self.write(self.target, onboarding.MASTERS[0], "changed")
        self.assertIn(onboarding.MASTERS[0],
                      onboarding.manifest_check(self.target, onboarding.listed_files(self.target))["changed"])

    def test_stale_approval_and_conflicts_stop_before_writes(self):
        plan = installer.reviewed_plan(self.source, self.target)
        self.write(self.target, onboarding.MASTERS[0], "product owned")
        with self.assertRaisesRegex(installer.InstallError, "conflict"):
            installer.apply(self.source, self.target, plan["approval_sha256"])
        self.assertFalse((self.target / onboarding.CONFIG_PATH).exists())
        (self.target / onboarding.MASTERS[0]).unlink()
        self.write(self.source, onboarding.MASTERS[0], "new source")
        self.refresh_manifest()
        with self.assertRaisesRegex(installer.InstallError, "approval does not match"):
            installer.apply(self.source, self.target, plan["approval_sha256"])
        self.assertFalse((self.target / onboarding.CONFIG_PATH).exists())

    def test_manifest_paths_cannot_install_product_traversal_or_case_duplicates(self):
        manifest = onboarding.read_json(self.source / onboarding.MANIFEST_PATH)
        for name in ("../outside.txt", "docs/ai/sdlc/../../../../outside.txt", "docs/ai/sdlc/CON.md",
                     "src/product.txt", "docs/ai/config/sdlc-project.json", "docs/ai/sdlc/file.md:stream"):
            with self.subTest(path=name):
                altered = {**manifest, "files": [*manifest["files"], {"path": name, "sha256": "0" * 64}]}
                self.write(self.source, onboarding.MANIFEST_PATH, json.dumps(altered))
                with self.assertRaises(installer.InstallError):
                    installer.reviewed_plan(self.source, self.target)
        self.write(self.source, onboarding.MANIFEST_PATH, json.dumps(
            {**manifest, "files": [*manifest["files"], manifest["files"][0]]}))
        with self.assertRaisesRegex(installer.InstallError, "duplicate"):
            installer.reviewed_plan(self.source, self.target)
        self.assertFalse((self.target / onboarding.CONFIG_PATH).exists())

    def test_existing_config_is_preserved_and_revision_change_is_not_an_upgrade(self):
        config = {"config_version": 1, "project": {"name": "Custom", "repository": "owner/product",
                                                 "local_state_namespace": "Custom"},
                  "framework": {"version": "3.0.0", "manifest_sha256": "a" * 64}}
        path = self.write(self.target, onboarding.CONFIG_PATH, json.dumps(config))
        original = path.read_bytes()
        self.install()
        self.assertEqual(path.read_bytes(), original)
        self.write(self.source, onboarding.MASTERS[0], "new framework")
        self.refresh_manifest()
        with self.assertRaisesRegex(installer.InstallError, "separate upgrade route"):
            installer.reviewed_plan(self.source, self.target)
        self.assertEqual(path.read_bytes(), original)

    def test_partial_failure_is_visible_and_can_be_replanned_without_overwrite(self):
        approved = installer.reviewed_plan(self.source, self.target)["approval_sha256"]
        original_open = Path.open

        def fail_config(path, mode="r", *args, **kwargs):
            if path == self.target / onboarding.CONFIG_PATH and mode == "xb":
                raise OSError("simulated unavailable destination")
            return original_open(path, mode, *args, **kwargs)

        with patch.object(Path, "open", fail_config):
            with self.assertRaisesRegex(installer.InstallError, "installation incomplete.*files created so far"):
                installer.apply(self.source, self.target, approved)
        self.assertFalse((self.target / onboarding.CONFIG_PATH).exists())
        self.assertEqual(self.install()["status"], "INSTALLED - ONBOARDING PENDING")

    def test_receipt_cannot_hide_listed_files_or_mismatched_identity(self):
        self.install()
        metadata = onboarding.installation_metadata(self.target)
        for mutation in ({"preserved_paths": [onboarding.MASTERS[0]]},
                         {"product_repository": "owner/another"}, {"manifest_sha256": "0" * 64}):
            with self.subTest(mutation=mutation):
                self.write(self.target, onboarding.INSTALLATION_PATH, json.dumps({**metadata, **mutation}))
                self.assertFalse(onboarding.manifest_check(self.target, onboarding.listed_files(self.target))["valid"])
                with self.assertRaises(installer.InstallError):
                    installer.reviewed_plan(self.source, self.target)

    def test_symlink_destination_is_refused(self):
        external = Path(self.temporary.name) / "external"
        external.mkdir()
        try:
            (self.target / "docs/ai").symlink_to(external, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"host cannot create symlinks: {error}")
        with self.assertRaisesRegex(installer.InstallError, "symlink/junction"):
            installer.reviewed_plan(self.source, self.target)
        self.assertEqual(list(external.iterdir()), [])

    @unittest.skipUnless(os.name == "nt", "Windows junction protection")
    def test_windows_junction_destination_is_refused(self):
        external = Path(self.temporary.name) / "external"
        external.mkdir()
        subprocess.run([os.environ["COMSPEC"], "/c", "mklink", "/J", str(self.target / "docs/ai"), str(external)],
                       check=True, capture_output=True)
        with self.assertRaisesRegex(installer.InstallError, "symlink/junction"):
            installer.reviewed_plan(self.source, self.target)
        self.assertEqual(list(external.iterdir()), [])

    def test_shipped_framework_installs_and_pinned_definitions_survive_source_removal(self):
        for name in onboarding.framework_files(onboarding.listed_files(REPOSITORY), REPOSITORY):
            self.write(self.source, name, (REPOSITORY / name).read_text(encoding="utf-8"))
        self.refresh_manifest()
        self.install()
        cli = subprocess.run(["python", "-B", str(self.target / "scripts/sdlc_onboarding.py"),
                              "--repository", str(self.target), "assess"], capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertEqual(json.loads(cli.stdout)["current_gate"], "G3")
        spec = importlib.util.spec_from_file_location("installed_regression", self.target / "scripts/sdlc_regression.py")
        regression = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(regression)
        for check in (regression.agent_skills(self.target), regression.references(self.target)):
            self.assertEqual(check["problems"], [], check)
        tests = [item["path"] for item in onboarding.read_json(self.target / onboarding.MANIFEST_PATH)["files"]
                 if item["path"].startswith("scripts/tests/test_")]
        self.assertNotIn("scripts/tests/test_product.py", tests)
        self.git(self.target, "add", ".")
        self.git(self.target, "commit", "-qm", "Install framework")
        spec = importlib.util.spec_from_file_location("installed_upgrade", self.target / "scripts/sdlc_upgrade.py")
        upgrade = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(upgrade)
        pin = upgrade.current_pin(self.target)
        self.write(self.target, "docs/sdlc-records/product/work/attempts/a1/attempt.json", json.dumps({
            "schema": "sdlc-evidence/1", "kind": "attempt", "work_id": "work",
            "payload": {"framework": pin},
        }))
        self.source.rename(self.source.with_name("source-unavailable"))
        _, raw = upgrade.show(self.target, "work", onboarding.MASTERS[0])
        self.assertEqual(raw, (self.target / onboarding.MASTERS[0]).read_bytes())


if __name__ == "__main__":
    unittest.main()
