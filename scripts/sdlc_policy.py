"""Read-only checker for the central SDLC policy (docs/ai/policy/sdlc-policy.json).

The policy is normative under SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md sections 44 through 47.
This tool only validates it and derives advisory answers from it; it grants no
approval, stage-start, profile confirmation, tier confirmation or authority.
"""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


POLICY_PATH = "docs/ai/policy/sdlc-policy.json"
VERSION = "sdlc-policy/2"
FLOOR_IDS = tuple(f"F{n}" for n in range(1, 16))
KINDS = {"process", "verification", "human-gate", "corrective"}
LEVERS = {"short_form", "chained_start", "single_plan_decision", "evidence_reuse"}
MASTERS = (
    "docs/ai/sdlc/SDLC_GOVERNANCE.md",
    "docs/ai/sdlc/SDLC_ARTIFACT_GOVERNANCE.md",
    "docs/ai/sdlc/SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md",
)
IMPLEMENTATION_FLOOR = (
    "gate-review-approval", "gate-plan-approval", "implementation", "implementation-verification",
    "implementation-review", "gate-human-acceptance", "commit-push",
)
REQUIREMENT_FLOOR = ("requirement-analysis", "requirement-analysis-verification", "gate-requirement-approval")
DESIGN_GROUP = ("architecture-security-design", "architecture-security-design-verification", "gate-architecture-decision")
RELEASE_FLOOR = (
    "release-readiness", "release-readiness-verification", "gate-release-approval",
    "gate-production-authorization", "production-deployment", "production-deployment-verification",
    "operational-readiness", "operational-readiness-verification", "gate-operational-acceptance",
)
NO_CHAIN = ("deployment", "production-deployment", "rollback", "retirement-execution")
RETIREMENT_FLOOR = ("retirement-plan-verification", "gate-retirement-approval", "retirement-execution", "retirement-verification")
SCREENING = ("NONE", "LIGHT", "FULL")
TERMINALS = {"STOP", "RETURN"}
PASSING = {"PASS", "PASSED", "COMPLETED", "VERIFIED", "APPROVED", "ACCEPTED", "YES"}
TRIAGE = ("TRIVIAL", "STANDARD", "COMPLEX")
TIERS = ("T0", "T1", "T2")
VERSION_CLASSES = ("PATCH", "MINOR", "MAJOR")
UPGRADE_GATES = ("gate-framework-upgrade-approval", "gate-framework-upgrade-adoption")


class PolicyError(Exception):
    pass


def load(root, path=None):
    file = Path(path) if path else Path(root) / POLICY_PATH
    if not file.is_file():
        raise PolicyError(f"policy not found: {file}")

    def no_duplicates(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            raise PolicyError("policy has duplicate keys")
        return dict(pairs)

    try:
        return json.loads(file.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)
    except json.JSONDecodeError as error:
        raise PolicyError(f"policy is not valid JSON: {error}") from error


def posix(path):
    text = str(path).replace("\\", "/")
    return text[2:] if text.startswith("./") else text


def glob_regex(pattern):
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z", re.IGNORECASE)


def matches(path, patterns):
    return any(glob_regex(p).match(posix(path)) for p in patterns)


def processes(policy):
    return {p.get("id"): p for p in policy.get("processes", []) if isinstance(p, dict)}


def is_subsequence(items, order):
    position = -1
    for item in items:
        if item not in order or order.index(item) <= position:
            return False
        position = order.index(item)
    return True


def validate(policy):
    errors = []
    if policy.get("policy_version") != VERSION:
        errors.append(f"policy_version must be {VERSION}")

    floor = [f.get("id") for f in policy.get("mandatory_floor", []) if isinstance(f, dict)]
    if sorted(floor) != sorted(FLOOR_IDS):
        errors.append(f"mandatory_floor must reference exactly {', '.join(FLOOR_IDS)}")

    known = processes(policy)
    if len(known) != len(policy.get("processes", [])):
        errors.append("process ids must be unique")
    for pid, process in known.items():
        if process.get("kind") not in KINDS:
            errors.append(f"process {pid}: unknown kind {process.get('kind')!r}")
    order = policy.get("lifecycle_order", [])
    for pid in order:
        if pid not in known:
            errors.append(f"lifecycle_order: unknown process {pid}")

    profiles = policy.get("profiles", {})
    rank = policy.get("profile_rank", [])
    if "STANDARD" not in profiles:
        errors.append("profile STANDARD is required")
    if sorted(rank) != sorted(profiles) or (rank and rank[-1] != "STANDARD"):
        errors.append("profile_rank must list every profile with STANDARD highest")
    selection = policy.get("profile_selection", {})
    if selection.get("default_when_unconfirmed") != "STANDARD":
        errors.append("profile_selection.default_when_unconfirmed must be STANDARD")
    for key in ("proposed_by", "confirmed_by", "escalation", "downgrade"):
        if not selection.get(key):
            errors.append(f"profile_selection.{key} is required")

    chain = policy.get("chained_start", {})
    for name, profile in profiles.items():
        sequence = profile.get("sequence", [])
        label = f"profile {name}"
        if not sequence or profile.get("entry") != sequence[0]:
            errors.append(f"{label}: entry must be the first process of its sequence")
        if not is_subsequence(sequence, order):
            errors.append(f"{label}: sequence must follow lifecycle_order without repeats or unknown processes")
        missing = [p for p in IMPLEMENTATION_FLOOR if p not in sequence]
        if missing:
            errors.append(f"{label}: removes mandatory floor stages {', '.join(missing)}")
        missing = [p for p in RELEASE_FLOOR if p not in sequence]
        if missing:
            errors.append(f"{label}: removes release and operations floor stages {', '.join(missing)} (F11, F12, F14)")
        if "requirement-analysis" in sequence and not all(p in sequence for p in DESIGN_GROUP):
            errors.append(f"{label}: Requirement stages need the conditional Architecture and Security Design stages (F13)")
        if "gate-production-authorization" in sequence and "production-deployment" in sequence:
            gate = sequence.index("gate-production-authorization")
            if sequence[gate + 1:gate + 2] != ["production-deployment"]:
                errors.append(f"{label}: production-deployment must immediately follow gate-production-authorization (F11)")
        if any(p in sequence for p in REQUIREMENT_FLOOR) and not all(p in sequence for p in REQUIREMENT_FLOOR):
            errors.append(f"{label}: Requirement stages must include analysis, verification and Human Requirement Approval together")
        if "requirement-analysis" not in sequence and profile.get("requires_current_approved_requirement") is not True:
            errors.append(f"{label}: a profile without Requirement stages must require a current approved Requirement")
        unknown = set(profile.get("levers", [])) - LEVERS
        if unknown:
            errors.append(f"{label}: unknown levers {', '.join(sorted(unknown))}")
        allowed = name in chain.get("allowed_profiles", [])
        if allowed != ("chained_start" in profile.get("levers", [])):
            errors.append(f"{label}: chained_start lever and chained_start.allowed_profiles disagree")
    if "STANDARD" in chain.get("allowed_profiles", []):
        errors.append("chained_start is not allowed for STANDARD")
    if not isinstance(chain.get("max_length"), int) or not 2 <= chain.get("max_length") <= 5:
        errors.append("chained_start.max_length must be an integer from 2 to 5")

    for t in policy.get("transitions", []):
        source, target = t.get("from"), t.get("to")
        if source not in known and source not in {"*", "*verification"}:
            errors.append(f"transition from unknown process {source}")
        if target not in known and target not in TERMINALS:
            errors.append(f"transition to unknown process {target}")
        if source == "finding-investigation" and target in {"implementation", "commit-push"}:
            errors.append("transition finding-investigation -> implementation breaks the no Finding-to-code floor (F5)")
        if target == "commit-push":
            errors.append("commit-push is reached only after Human Acceptance in a profile sequence, never by transition")
        if target in known and known[target].get("kind") == "human-gate":
            errors.append(f"transition into human gate {target} is not permitted; gates are reached in sequence")

    triage = policy.get("investigation_triage", {})
    for tier in TRIAGE:
        if tier not in triage:
            errors.append(f"investigation_triage.{tier} is required")
        elif triage[tier].get("next") != "corrective-change-decision":
            errors.append(f"investigation_triage.{tier}.next must be corrective-change-decision")

    tiers = policy.get("amendment_tiers", {})
    for tier in TIERS:
        route = tiers.get(tier, {}).get("route", [])
        if not route:
            errors.append(f"amendment_tiers.{tier}.route is required")
            continue
        if route[:2] != ["exact-human-approval", "application"]:
            errors.append(f"amendment_tiers.{tier}: route must start with exact-human-approval, application")
        if not any(step.startswith("independent-") for step in route):
            errors.append(f"amendment_tiers.{tier}: route needs an independent check")
        if not any(step in {"scoped-audit", "full-audit"} for step in route):
            errors.append(f"amendment_tiers.{tier}: route needs an audit")
    t2 = tiers.get("T2", {}).get("route", [])
    for step in ("independent-verification", "independent-review", "full-audit", "baseline-adoption"):
        if step not in t2:
            errors.append(f"amendment_tiers.T2 must keep {step} (F10)")
    if tuple(tiers.get("master_paths", [])) != MASTERS:
        errors.append("amendment_tiers.master_paths must be exactly the three Master files")
    errors += validate_lifecycle(policy, known)
    errors += validate_evolution(policy)
    errors += validate_framework_routes(policy)
    return errors


def validate_framework_routes(policy):
    routes = policy.get("framework_change_routes")
    if not isinstance(routes, dict):
        return ["framework_change_routes is required"]
    errors = []
    required = {"selection": "explicit-human-per-request", "scope": "framework-only", "product_changes": False}
    for key, value in required.items():
        if routes.get(key) != value or type(routes.get(key)) is not type(value):
            errors.append(f"framework_change_routes.{key} must be {value!r}")
    direct = routes.get("DIRECT_EDIT", {})
    expected = {
        "route": ["source-investigation", "direct-edit", "tests-and-regression", "full-audit", "baseline-adoption"],
        "intermediate_records_required": False, "bootstrap_before_edit": False,
        "audit_independent": True, "audit_result": "CONSISTENT",
        "audit_findings": "direct-correct-and-full-reaudit", "audit_authorization_required": True,
        "activation": "explicit-human-adoption", "in_flight_work": "preserve-pins",
    }
    if not isinstance(direct, dict):
        return errors + ["framework_change_routes.DIRECT_EDIT must be an object"]
    for key, value in expected.items():
        if direct.get(key) != value or type(direct.get(key)) is not type(value):
            errors.append(f"framework_change_routes.DIRECT_EDIT.{key} must be {value!r}")
    governed = routes.get("GOVERNED", {})
    if not isinstance(governed, dict) or governed.get("route") != [
        "finding-or-enhancement-investigation", "corrective-change-decision", "tier-route"
    ]:
        errors.append("framework_change_routes.GOVERNED must preserve the existing investigation and tier route")
    return errors


def validate_evolution(policy):
    errors = []
    evolution = policy.get("framework_evolution")
    if not isinstance(evolution, dict):
        return ["framework_evolution is required (F15)"]
    versioning = evolution.get("versioning", {})
    if versioning.get("scheme") != "semver" or sorted(versioning.get("classes", {})) != sorted(VERSION_CLASSES):
        errors.append("framework_evolution.versioning must be semver with PATCH, MINOR and MAJOR classes")
    minimum = versioning.get("tier_minimum", {})
    if sorted(minimum) != sorted(TIERS) or any(minimum[t] not in VERSION_CLASSES for t in minimum):
        errors.append("framework_evolution.versioning.tier_minimum must map T0, T1 and T2 to a version class")
    elif any(VERSION_CLASSES.index(minimum[t]) < VERSION_CLASSES.index("MINOR") for t in ("T1", "T2")):
        errors.append("framework_evolution: a normative (T1 or T2) change is at least MINOR")
    if evolution.get("compatibility", {}).get("window") != "current-and-previous-major":
        errors.append("framework_evolution.compatibility.window must be current-and-previous-major")
    pinning = evolution.get("pinning", {})
    if not all(pinning.get(k) for k in ("config_field", "work_id_field", "rule", "unrecorded", "mismatch")):
        errors.append("framework_evolution.pinning must define config_field, work_id_field, rule, unrecorded and mismatch (F15)")
    route = evolution.get("upgrade_route", [])
    if not all(g in route for g in UPGRADE_GATES) or not route or route[-1] != UPGRADE_GATES[1]:
        errors.append("framework_evolution.upgrade_route must include the upgrade approval and end with Human Framework Upgrade Adoption (F15)")
    else:
        for step in ("regression-and-compatibility-check", "governance-audit"):
            if step not in route or route.index(step) > route.index(UPGRADE_GATES[1]):
                errors.append(f"framework_evolution.upgrade_route needs {step} before adoption (F15)")
    metrics = evolution.get("metrics", {})
    if metrics.get("advisory") is not True or metrics.get("gate") is not False or metrics.get("per_person") is not False:
        errors.append("framework_evolution.metrics must be advisory, never a gate and never per person")
    if evolution.get("feedback", {}).get("blocks_product_work") is not False:
        errors.append("framework_evolution.feedback must never block product work")
    return errors


def minimum_version_class(policy, tier_id):
    return policy["framework_evolution"]["versioning"]["tier_minimum"].get(tier_id)


def validate_lifecycle(policy, known):
    errors = []
    conditions = policy.get("conditions", {})
    for pid, process in known.items():
        for name in process.get("conditions", []):
            if name not in conditions:
                errors.append(f"process {pid}: unknown condition {name}")
    for pid in RELEASE_FLOOR:
        if "release-required" not in known.get(pid, {}).get("conditions", []):
            errors.append(f"process {pid} must be conditioned on release-required")
    if known.get("architecture-security-design", {}).get("conditions") != ["asd-required"]:
        errors.append("architecture-security-design must be conditioned only on asd-required (F13)")
    for pid in NO_CHAIN:
        if known.get(pid, {}).get("no_chain") is not True:
            errors.append(f"process {pid} must be no_chain (F11, F14)")
    order = policy.get("lifecycle_order", [])
    if all(p in order for p in ("gate-release-approval", "gate-production-authorization")) and \
            order.index("gate-release-approval") > order.index("gate-production-authorization"):
        errors.append("gate-release-approval must precede gate-production-authorization (F12)")

    retirement = policy.get("retirement_order", [])
    for pid in retirement:
        if pid not in known:
            errors.append(f"retirement_order: unknown process {pid}")
    if not is_subsequence(RETIREMENT_FLOOR, retirement):
        errors.append("retirement_order must keep verification, Human Retirement Approval before execution, and retirement verification (F14)")

    entries = policy.get("entry_types", {})
    profiles = policy.get("profiles", {})
    for name in ("NEW_PRODUCT", "CHANGE", "OPERATIONAL_INCIDENT", "RETIREMENT"):
        if name not in entries:
            errors.append(f"entry_types.{name} is required")
    for name, entry_type in entries.items():
        allowed = entry_type.get("allowed_profiles", [])
        if not allowed or any(p not in profiles for p in allowed):
            errors.append(f"entry_types.{name}: allowed_profiles must name known profiles")
        for condition in entry_type.get("implied_conditions", []):
            if condition not in conditions:
                errors.append(f"entry_types.{name}: unknown implied condition {condition}")
        for pid in entry_type.get("sequence", []):
            if pid not in known:
                errors.append(f"entry_types.{name}: unknown process {pid}")
    if "asd-required" not in entries.get("NEW_PRODUCT", {}).get("implied_conditions", []):
        errors.append("entry_types.NEW_PRODUCT must imply asd-required (F13)")
    if entries.get("RETIREMENT", {}).get("sequence") != retirement:
        errors.append("entry_types.RETIREMENT.sequence must equal retirement_order")
    if entries.get("RETIREMENT", {}).get("allowed_profiles") != ["STANDARD"]:
        errors.append("entry_types.RETIREMENT allows only STANDARD")

    completion = policy.get("completion", {})
    if completion.get("released") != "gate-operational-acceptance" or completion.get("no_release") != "commit-push":
        errors.append("completion must be gate-operational-acceptance when released and commit-push otherwise (F14)")
    if tuple(policy.get("security_privacy_screening", {}).get("results", {})) != SCREENING:
        errors.append("security_privacy_screening.results must be NONE, LIGHT and FULL (F13)")
    return errors


def condition_state(process, facts):
    """Return None when unconditional, True/False when facts are known, or the condition list when unknown."""
    needed = process.get("conditions", [])
    if not needed:
        return None
    if facts is None:
        return needed
    return all(c in facts for c in needed)


def resolve_from(policy, sequence, index, facts):
    """First applicable process at or after index; skipped processes are reported."""
    known, skipped = processes(policy), []
    while index < len(sequence):
        state = condition_state(known[sequence[index]], facts)
        if state is False:
            skipped.append(sequence[index])
            index += 1
            continue
        return sequence[index], skipped
    return "COMPLETE", skipped


def sequence_for(policy, profile_name, entry=None):
    if entry:
        entry_type = policy["entry_types"].get(entry)
        if entry_type is None:
            raise PolicyError(f"unknown entry type {entry}")
        if "sequence" in entry_type:
            return entry_type["sequence"]
    return policy["profiles"][profile_name]["sequence"]


def changed_from_git(root, base):
    def git(*args):
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        if result.returncode:
            raise PolicyError(result.stderr.strip() or f"git {' '.join(args)} failed")
        return [line for line in result.stdout.splitlines() if line.strip()]

    return sorted(set(git("diff", "--name-only", base)) | set(git("ls-files", "--others", "--exclude-standard")))


def classify(policy, changed, declared=(), current=None):
    if not changed:
        raise PolicyError("no changed paths supplied")
    rules = policy["classification"]
    paths = [posix(p) for p in changed]
    triggers = {}
    for trigger in rules["escalation_triggers"]:
        hits = [p for p in paths if trigger.get("patterns") and matches(p, trigger["patterns"])]
        if hits:
            triggers[trigger["id"]] = hits
    known_triggers = {t["id"] for t in rules["escalation_triggers"]}
    for name in declared:
        if name not in known_triggers:
            raise PolicyError(f"unknown trigger {name}; known: {', '.join(sorted(known_triggers))}")
        triggers.setdefault(name, ["declared"])
    if len(paths) > rules["streamlined_max_changed_files"]:
        triggers.setdefault("size", [f"{len(paths)} files"])

    docs_or_tests = all(matches(p, rules["documentation_patterns"]) or matches(p, rules["test_patterns"]) for p in paths)
    if triggers:
        profile = "STANDARD"
        reason = "escalation triggers present"
    elif docs_or_tests:
        profile = "MINIMAL"
        reason = "documentation-only or test-only change"
    else:
        profile = "STREAMLINED"
        reason = "small change with no escalation trigger"

    result = {
        "proposed_profile": profile, "reason": reason, "triggers": triggers, "changed": paths,
        "conditions": ["Human confirmation is required before the profile applies; unconfirmed work uses STANDARD."],
    }
    if profile == "MINIMAL":
        result["conditions"].append("Valid only if the change traces to a current approved Requirement and changes no product behavior.")
    if current:
        rank = policy["profile_rank"]
        if current not in rank:
            raise PolicyError(f"unknown current profile {current}")
        if rank.index(profile) > rank.index(current):
            result["transition"] = f"ESCALATE {current} -> {profile} (automatic; stop at the next safe boundary)"
        elif rank.index(profile) < rank.index(current):
            result["transition"] = f"KEEP {current}; a downgrade to {profile} needs an explicit Human decision"
        else:
            result["transition"] = f"KEEP {current}"
    return result


def tier(policy, changed, editorial=False):
    if not changed:
        raise PolicyError("no changed paths supplied")
    rules = policy["amendment_tiers"]
    rows, product = [], []
    for path in (posix(p) for p in changed):
        if path in rules["master_paths"]:
            rows.append((path, "T2"))
        elif matches(path, rules["governance_patterns"]):
            rows.append((path, "T0" if editorial else "T1"))
        else:
            product.append(path)
    result = {"paths": dict(rows), "product_paths": product}
    if rows and product:
        result["error"] = "Governance and product changes must be separate change sets."
    if rows:
        highest = max((t for _, t in rows), key=TIERS.index)
        result.update(proposed_tier=highest, route=rules[highest]["route"],
                      minimum_version_class=minimum_version_class(policy, highest))
        if highest == "T0":
            result["condition"] = "T0 must be confirmed by the independent combined check; any normative effect escalates to T1 and stops."
    else:
        result["proposed_tier"] = None
        result["note"] = "No governance artifact changed; use a product execution profile."
    return result


def framework_route(policy, changed, selected=None):
    if not changed:
        raise PolicyError("no changed paths supplied")
    paths = [posix(path) for path in changed]
    for path in paths:
        if path.startswith("/") or ":" in path or any(part in {"", ".", ".."} for part in path.split("/")):
            raise PolicyError(f"framework path must be repository-relative without traversal: {path}")
    assessment = tier(policy, paths)
    if assessment.get("product_paths"):
        raise PolicyError("framework-only route excludes product or unrecognized paths: " + ", ".join(assessment["product_paths"]))
    routes = policy["framework_change_routes"]
    if selected is not None and selected not in {"DIRECT_EDIT", "GOVERNED"}:
        raise PolicyError(f"unknown framework route {selected}")
    result = {
        "advisory": "Route guidance only; not authorization, audit, approval or adoption.",
        "paths": paths, "proposed_tier": assessment["proposed_tier"],
        "available_routes": ["DIRECT_EDIT", "GOVERNED"],
        "selection_required": selected is None,
    }
    if selected is not None:
        result["selected_route"] = selected
        result["route"] = routes[selected]["route"] if selected == "DIRECT_EDIT" else [
            "finding-or-enhancement-investigation", "corrective-change-decision", *assessment["route"]
        ]
    return result


def next_step(policy, profile_name, after, outcome="PASS", facts=None, entry=None):
    profiles, known = policy["profiles"], processes(policy)
    if profile_name not in profiles:
        raise PolicyError(f"unknown profile {profile_name}")
    if after not in known:
        raise PolicyError(f"unknown process {after}")
    outcome = outcome.upper()
    for t in policy["transitions"]:
        source = t["from"]
        applies = source == after or source == "*" or (source == "*verification" and known[after]["kind"] == "verification")
        if applies and t["outcome"] == outcome:
            return describe(policy, profile_name, t["to"], f"transition on {outcome}", facts)
    if outcome not in PASSING:
        return describe(policy, profile_name, "STOP", f"no transition for outcome {outcome}", facts)
    sequence = sequence_for(policy, profile_name, entry)
    if after not in sequence:
        if entry and policy["entry_types"][entry].get("continues_as"):
            return describe(policy, profile_name, "RETURN", f"continue as {policy['entry_types'][entry]['continues_as']} from the affected stage", facts)
        return describe(policy, profile_name, "RETURN", "corrective process completed; return to the affected stage", facts)
    target, skipped = resolve_from(policy, sequence, sequence.index(after) + 1, facts)
    reason = "sequence completed" if target == "COMPLETE" else "next in sequence"
    result = describe(policy, profile_name, target, reason, facts, sequence)
    if skipped:
        result["skipped"] = {pid: known[pid]["conditions"] for pid in skipped}
    return result


def describe(policy, profile_name, target, reason, facts=None, sequence=None):
    known, profile = processes(policy), policy["profiles"][profile_name]
    sequence = sequence or profile["sequence"]
    result = {"profile": profile_name, "next": target, "reason": reason}
    if target not in known:
        return result
    kind = known[target]["kind"]
    result["kind"] = kind
    state = condition_state(known[target], facts)
    if isinstance(state, list):
        result["condition"] = {c: policy["conditions"][c] for c in state}
        if target in sequence:
            otherwise, _ = resolve_from(policy, sequence, sequence.index(target) + 1, [])
            result["if_condition_false"] = otherwise
    if kind == "human-gate":
        result["requires"] = "explicit Human decision"
        if target == "gate-review-approval" and "single_plan_decision" in profile["levers"]:
            result["note"] = "One message may give Review and Plan Approval if it states both explicitly; record each gate separately."
        return result
    result["requires"] = "explicit human stage-start"
    if known[target].get("no_chain"):
        result["note"] = "Never chained; needs its own stage-start and the applicable Human authorization."
        return result
    if "chained_start" in profile["levers"] and target in sequence:
        chain = []
        for pid in sequence[sequence.index(target):]:
            process = known[pid]
            if process["kind"] == "human-gate" or process.get("no_chain") or len(chain) == policy["chained_start"]["max_length"]:
                break
            if condition_state(process, facts) is False:
                continue
            chain.append(pid)
        if len(chain) > 1:
            result["chainable"] = chain
    return result


def check_chain(policy, profile_name, chain, facts=None):
    errors, known = [], processes(policy)
    profile = policy["profiles"].get(profile_name)
    if profile is None:
        return [f"unknown profile {profile_name}"]
    if profile_name not in policy["chained_start"]["allowed_profiles"]:
        errors.append(f"profile {profile_name} does not allow chained start")
    if len(chain) < 2:
        errors.append("a chain names at least two processes")
    if len(chain) > policy["chained_start"]["max_length"]:
        errors.append(f"a chain names at most {policy['chained_start']['max_length']} processes")
    for pid in chain:
        if pid not in known:
            errors.append(f"unknown process {pid}")
        elif known[pid]["kind"] == "human-gate":
            errors.append(f"{pid} is a human gate and cannot be chained")
        elif known[pid].get("no_chain"):
            errors.append(f"{pid} is no_chain and needs its own stage-start")
    sequence = [p for p in profile["sequence"] if condition_state(known[p], facts) is not False]
    if all(p in sequence for p in chain) and chain:
        start = sequence.index(chain[0])
        if sequence[start:start + len(chain)] != list(chain):
            errors.append("chained processes must be consecutive in the profile sequence")
    elif chain:
        errors.append("every chained process must be in the profile sequence")
    return errors


def entry(policy, entry_type, profile_name="STANDARD", facts=None, current=None):
    """Remaining stages for a work item of entry_type, given its last completed process.

    facts=None means the conditions are not yet recorded: conditional stages stay listed and are
    marked with the conditions that would skip them. A list means named conditions are true and
    all others false.
    """
    known = processes(policy)
    definition = policy["entry_types"].get(entry_type)
    if definition is None:
        raise PolicyError(f"unknown entry type {entry_type}; known: {', '.join(policy['entry_types'])}")
    if profile_name not in policy["profiles"]:
        raise PolicyError(f"unknown profile {profile_name}")
    unknown = [f for f in facts or [] if f not in policy["conditions"]]
    if unknown:
        raise PolicyError(f"unknown condition {', '.join(unknown)}; known: {', '.join(policy['conditions'])}")
    implied = set(definition.get("implied_conditions", []))
    recorded = None if facts is None else set(facts) | implied
    result = {"entry_type": entry_type, "profile": profile_name, "description": definition["description"],
              "conditions_true": sorted(recorded if recorded is not None else implied)}
    if recorded is None:
        result["conditions_recorded"] = False
    if profile_name not in definition["allowed_profiles"]:
        result["error"] = f"{entry_type} allows only {', '.join(definition['allowed_profiles'])}; escalate the profile"
        return result
    sequence = sequence_for(policy, profile_name, entry_type)
    start = 0
    if current:
        if current not in sequence:
            raise PolicyError(f"{current} is not in the {entry_type} sequence for {profile_name}")
        start = sequence.index(current) + 1
    stages, skipped = [], []
    for pid in sequence[start:]:
        needed = known[pid].get("conditions", [])
        if recorded is not None and not all(c in recorded for c in needed):
            skipped.append({"id": pid, "unmet": [c for c in needed if c not in recorded]})
            continue
        stage = {"id": pid, "name": known[pid]["name"], "kind": known[pid]["kind"]}
        open_conditions = [c for c in needed if c not in implied] if recorded is None else []
        if open_conditions:
            stage["conditional_on"] = open_conditions
        stages.append(stage)
    result.update(remaining=stages, skipped=skipped,
                  human_gates=[s["id"] for s in stages if s["kind"] == "human-gate"],
                  completes_at=stages[-1]["id"] if stages else (current or "COMPLETE"))
    if definition.get("continues_as"):
        result["continues_as"] = definition["continues_as"]
        result["note"] = "After Finding Investigation and the Corrective Change Decision, any correction continues as a CHANGE through release and deployment."
    if recorded is not None and "release-required" not in recorded and entry_type in {"NEW_PRODUCT", "CHANGE"}:
        result["release_note"] = "release-required is false only when the Human has explicitly recorded NO RELEASE NEEDED; otherwise pass --condition release-required."
    if policy["profiles"][profile_name].get("requires_current_approved_requirement"):
        result["precondition"] = "A current approved Requirement must exist and must not change."
    return result


def explain(policy):
    lines = ["# SDLC Policy", "", f"> {policy['authority']}", "", "## Mandatory control floor", ""]
    lines += [f"- **{f['id']}** {f['control']} ({f['source']})" for f in policy["mandatory_floor"]]
    lines += ["", "## Execution profiles", "", "| Profile | Entry | Levers | Description |", "|---|---|---|---|"]
    for name in reversed(policy["profile_rank"]):
        p = policy["profiles"][name]
        lines.append(f"| {name} | {p['entry']} | {', '.join(p['levers'])} | {p['description']} |")
    lines += ["", "Selection: " + "; ".join(f"{k}: {v}" for k, v in policy["profile_selection"].items()), "",
              "Escalation triggers: " + ", ".join(t["id"] for t in policy["classification"]["escalation_triggers"]), "",
              "## Entry types", ""]
    lines += [f"- **{name}** (profiles: {', '.join(e['allowed_profiles'])}): {e['description']}" for name, e in policy["entry_types"].items()]
    lines += ["", "## Stage conditions", ""]
    lines += [f"- **{name}**: {text}" for name, text in policy["conditions"].items()]
    lines += ["", f"Completion: {policy['completion']['rule']}", "", "## Security and privacy screening", ""]
    lines += [f"- **{name}**: {text}" for name, text in policy["security_privacy_screening"]["results"].items()]
    lines += ["", "## Investigation triage", ""]
    lines += [f"- **{t}** ({policy['investigation_triage'][t]['report']}): {policy['investigation_triage'][t]['criteria']}" for t in TRIAGE]
    lines += ["", "## Governance amendment tiers", ""]
    for t in TIERS:
        tier_def = policy["amendment_tiers"][t]
        lines.append(f"- **{t} {tier_def['name']}**: {tier_def['criteria']}. Route: {' -> '.join(tier_def['route'])}")
    lines += ["", "## Framework change routes", "", "Explicit Human selection per framework request; product paths are excluded."]
    for name in ("DIRECT_EDIT", "GOVERNED"):
        lines.append(f"- **{name}**: {' -> '.join(policy['framework_change_routes'][name]['route'])}")
    return "\n".join(lines) + "\n"


def parse_facts(values):
    if values is None:
        return None
    return [v.strip() for value in values for v in value.split(",") if v.strip()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repository", default=".")
    parser.add_argument("--policy")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    commands.add_parser("explain")
    sub = commands.add_parser("route", help="framework-only route guidance; never executes or authorizes a change")
    sub.add_argument("--route", choices=("DIRECT_EDIT", "GOVERNED"))
    sub.add_argument("paths", nargs="+")
    for name in ("classify", "tier"):
        sub = commands.add_parser(name)
        sub.add_argument("paths", nargs="*")
        sub.add_argument("--git-diff", metavar="BASE", help="use files changed since BASE plus untracked files")
        if name == "classify":
            sub.add_argument("--trigger", action="append", default=[], help="declare a non-path trigger")
            sub.add_argument("--current", help="current confirmed profile")
        else:
            sub.add_argument("--editorial", action="store_true", help="the proposer declares the change editorial")
    condition_help = "a stage condition that is true; when any is given, unnamed conditions are false"
    sub = commands.add_parser("next")
    sub.add_argument("--profile", required=True)
    sub.add_argument("--after", required=True)
    sub.add_argument("--outcome", default="PASS")
    sub.add_argument("--entry", help="entry type (default: the profile sequence)")
    sub.add_argument("--condition", action="append", help=condition_help)
    sub.add_argument("--no-conditions", action="store_true", help="all stage conditions are false")
    sub = commands.add_parser("chain")
    sub.add_argument("--profile", required=True)
    sub.add_argument("--condition", action="append", help=condition_help)
    sub.add_argument("processes", nargs="+")
    sub = commands.add_parser("entry")
    sub.add_argument("--type", required=True, dest="entry_type")
    sub.add_argument("--profile", default="STANDARD")
    sub.add_argument("--condition", action="append", help=condition_help)
    sub.add_argument("--no-conditions", action="store_true", help="all stage conditions are recorded as false")
    sub.add_argument("--current", help="last completed process")
    args = parser.parse_args(argv)

    try:
        policy = load(args.repository, args.policy)
        if args.command == "validate":
            errors = validate(policy)
            print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
            return 2 if errors else 0
        if validate(policy):
            raise PolicyError("policy is invalid; run 'validate'")
        if args.command == "explain":
            sys.stdout.write(explain(policy))
            return 0
        if args.command == "route":
            print(json.dumps(framework_route(policy, args.paths, args.route), indent=2))
            return 0
        if args.command in {"classify", "tier"}:
            changed = changed_from_git(args.repository, args.git_diff) if args.git_diff else args.paths
            result = classify(policy, changed, args.trigger, args.current) if args.command == "classify" else tier(policy, changed, args.editorial)
            print(json.dumps(result, indent=2))
            return 2 if result.get("error") else 0
        if args.command == "next":
            facts = [] if args.no_conditions else parse_facts(args.condition)
            print(json.dumps(next_step(policy, args.profile, args.after, args.outcome, facts, args.entry), indent=2))
            return 0
        if args.command == "entry":
            result = entry(policy, args.entry_type, args.profile, [] if args.no_conditions else parse_facts(args.condition), args.current)
            print(json.dumps(result, indent=2))
            return 2 if result.get("error") else 0
        errors = check_chain(policy, args.profile, args.processes, parse_facts(args.condition))
        print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
        return 2 if errors else 0
    except PolicyError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
