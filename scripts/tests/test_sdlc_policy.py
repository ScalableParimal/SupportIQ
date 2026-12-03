import copy
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("sdlc_policy", ROOT / "scripts" / "sdlc_policy.py")
policy_tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(policy_tool)


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = policy_tool.load(ROOT)

    def policy(self):
        return copy.deepcopy(self.base)

    def test_repository_policy_is_valid(self):
        self.assertEqual(policy_tool.validate(self.base), [])

    def test_weakening_the_floor_is_rejected(self):
        cases = {
            "removes mandatory floor stages implementation-review": lambda p: p["profiles"]["MINIMAL"]["sequence"].remove("implementation-review"),
            "breaks the no Finding-to-code floor": lambda p: p["transitions"].append({"from": "finding-investigation", "outcome": "X", "to": "implementation"}),
            "chained_start is not allowed for STANDARD": lambda p: (p["chained_start"]["allowed_profiles"].append("STANDARD"), p["profiles"]["STANDARD"]["levers"].append("chained_start")),
            "T2 must keep full-audit": lambda p: p["amendment_tiers"]["T2"]["route"].remove("full-audit"),
            "mandatory_floor must reference exactly": lambda p: p["mandatory_floor"].pop(),
            "must require a current approved Requirement": lambda p: p["profiles"]["MINIMAL"].pop("requires_current_approved_requirement"),
            "default_when_unconfirmed must be STANDARD": lambda p: p["profile_selection"].update(default_when_unconfirmed="MINIMAL"),
        }
        for expected, mutate in cases.items():
            with self.subTest(expected):
                policy = self.policy()
                mutate(policy)
                self.assertTrue(any(expected in e for e in policy_tool.validate(policy)), policy_tool.validate(policy))

    def test_classify_profiles_and_escalation(self):
        self.assertEqual(policy_tool.classify(self.base, ["README.md", "tests/test_app.py"])["proposed_profile"], "MINIMAL")
        self.assertEqual(policy_tool.classify(self.base, ["src/app.py"])["proposed_profile"], "STREAMLINED")
        secure = policy_tool.classify(self.base, ["src/auth/login.py"], current="STREAMLINED")
        self.assertEqual((secure["proposed_profile"], list(secure["triggers"])), ("STANDARD", ["security"]))
        self.assertTrue(secure["transition"].startswith("ESCALATE"))
        declared = policy_tool.classify(self.base, ["docs/guide.md"], declared=["requirement-change"])
        self.assertEqual(declared["proposed_profile"], "STANDARD")
        many = policy_tool.classify(self.base, [f"src/m{i}.py" for i in range(11)])
        self.assertIn("size", many["triggers"])
        down = policy_tool.classify(self.base, ["README.md"], current="STANDARD")
        self.assertIn("needs an explicit Human decision", down["transition"])

    def test_amendment_tiers(self):
        self.assertEqual(policy_tool.tier(self.base, ["docs/ai/sdlc/SDLC_GOVERNANCE.md", ".github/agents/x.agent.md"], editorial=True)["proposed_tier"], "T2")
        self.assertEqual(policy_tool.tier(self.base, ["docs/ai/policy/sdlc-policy.json"])["proposed_tier"], "T1")
        self.assertEqual(policy_tool.tier(self.base, [".github/skills/a/SKILL.md"], editorial=True)["proposed_tier"], "T0")
        self.assertIn("error", policy_tool.tier(self.base, [".github/skills/a/SKILL.md", "src/app.py"]))

    def test_framework_route_requires_selection_and_preserves_governed_route(self):
        paths = ["docs/ai/sdlc/SDLC_GOVERNANCE.md"]
        unselected = policy_tool.framework_route(self.base, paths)
        self.assertTrue(unselected["selection_required"])
        self.assertNotIn("selected_route", unselected)
        direct = policy_tool.framework_route(self.base, paths, "DIRECT_EDIT")
        self.assertEqual(direct["route"], ["source-investigation", "direct-edit", "tests-and-regression", "full-audit", "baseline-adoption"])
        governed = policy_tool.framework_route(self.base, paths, "GOVERNED")
        self.assertEqual(governed["route"][-6:], self.base["amendment_tiers"]["T2"]["route"])
        self.assertEqual(policy_tool.framework_route(self.base, ["scripts/sdlc_install.py"], "DIRECT_EDIT")["selected_route"], "DIRECT_EDIT")
        for path in ("src/app.py", "docs/ai/config/sdlc-project.json", "docs/ai/config/sdlc-installation.json",
                     "../docs/ai/x.md", "C:\\docs\\ai\\x.md"):
            with self.subTest(path=path), self.assertRaises(policy_tool.PolicyError):
                policy_tool.framework_route(self.base, [*paths, path], "DIRECT_EDIT")

    def test_direct_route_cannot_weaken_audit_adoption_or_product_isolation(self):
        mutations = {
            "audit_independent": False, "audit_result": "PASS", "audit_authorization_required": False,
            "activation": "automatic", "in_flight_work": "migrate",
            "route": ["direct-edit", "scoped-audit"],
        }
        for key, value in mutations.items():
            with self.subTest(key=key):
                policy = self.policy()
                policy["framework_change_routes"]["DIRECT_EDIT"][key] = value
                self.assertTrue(any(f"DIRECT_EDIT.{key}" in error for error in policy_tool.validate(policy)))
        policy = self.policy()
        policy["framework_change_routes"]["product_changes"] = True
        self.assertTrue(any("product_changes" in error for error in policy_tool.validate(policy)))

    def test_next_step_and_chains(self):
        nxt = policy_tool.next_step(self.base, "STREAMLINED", "gate-plan-approval")
        self.assertEqual(nxt["chainable"], ["implementation", "implementation-verification", "implementation-review"])
        self.assertNotIn("chainable", policy_tool.next_step(self.base, "STANDARD", "gate-plan-approval"))
        self.assertEqual(policy_tool.next_step(self.base, "MINIMAL", "implementation-verification", "findings")["next"], "finding-investigation")
        self.assertEqual(policy_tool.next_step(self.base, "STANDARD", "finding-investigation", "FINDING CONFIRMED")["next"], "corrective-change-decision")
        self.assertEqual(policy_tool.next_step(self.base, "STANDARD", "implementation", "SOMETHING ODD")["next"], "STOP")
        self.assertEqual(policy_tool.check_chain(self.base, "MINIMAL", ["implementation", "implementation-verification"]), [])
        self.assertTrue(policy_tool.check_chain(self.base, "STANDARD", ["implementation", "implementation-verification"]))
        self.assertTrue(policy_tool.check_chain(self.base, "STREAMLINED", ["implementation", "implementation-review"]))

    def test_lifecycle_floor_is_enforced(self):
        cases = {
            "removes release and operations floor stages gate-production-authorization": lambda p: p["profiles"]["MINIMAL"]["sequence"].remove("gate-production-authorization"),
            "production-deployment": lambda p: next(x for x in p["processes"] if x["id"] == "production-deployment").pop("no_chain"),
            "asd-required": lambda p: p["entry_types"]["NEW_PRODUCT"].update(implied_conditions=[]),
        }
        for expected, mutate in cases.items():
            with self.subTest(expected):
                policy = self.policy()
                mutate(policy)
                self.assertTrue(any(expected in e for e in policy_tool.validate(policy)), policy_tool.validate(policy))

    def test_conditional_stages_and_entry_types(self):
        skipped = policy_tool.next_step(self.base, "STANDARD", "gate-requirement-approval", facts=[])
        self.assertEqual(skipped["next"], "implementation-planning")
        self.assertIn("architecture-security-design", [s["id"] if isinstance(s, dict) else s for s in skipped["skipped"]])
        unknown = policy_tool.next_step(self.base, "STANDARD", "gate-requirement-approval")
        self.assertEqual((unknown["next"], unknown["if_condition_false"]), ("architecture-security-design", "implementation-planning"))
        self.assertEqual(policy_tool.next_step(self.base, "STANDARD", "production-deployment-verification", "ROLLBACK REQUIRED")["next"], "rollback")
        self.assertIn("no_chain", " ".join(policy_tool.check_chain(self.base, "STREAMLINED", ["deployment", "deployment-verification"])))
        released = policy_tool.entry(self.base, "CHANGE", "STREAMLINED", ["release-required"], "commit-push")
        self.assertEqual(released["completes_at"], "gate-operational-acceptance")
        self.assertIn("gate-production-authorization", released["human_gates"])
        self.assertEqual(policy_tool.entry(self.base, "CHANGE", "STREAMLINED", [], "commit-push")["completes_at"], "commit-push")
        unrecorded = policy_tool.entry(self.base, "CHANGE", "STANDARD", current="gate-requirement-approval")
        self.assertEqual((unrecorded["skipped"], unrecorded["remaining"][0]["conditional_on"]), ([], ["asd-required"]))
        self.assertIn("error", policy_tool.entry(self.base, "NEW_PRODUCT", "STREAMLINED"))
        self.assertEqual(policy_tool.entry(self.base, "RETIREMENT")["completes_at"], "retirement-verification")


if __name__ == "__main__":
    unittest.main()
