"""Automated governance regression for the SDLC framework (SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md §46.6).

Runs read-only structural checks over the installed framework: manifest and changelog agreement,
central policy validity, floor-control coverage in the Masters, agent-to-skill bindings, resolution
of framework path references, integration of the framework DIRECT_EDIT route (§47) and acceptance of the
compatibility fixtures by the current tools.

Advisory only. A PASS is not a Governance Audit, verification, approval or adoption, and a FAIL
never blocks product work by itself; it is input to the framework upgrade route.
"""

import argparse
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import sys


def _load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


onboarding = _load("sdlc_onboarding")
evidence = _load("sdlc_evidence")
policy_tool = _load("sdlc_policy")
records = onboarding.records

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
FIXTURES = "scripts/tests/fixtures/compat"
TRACEABILITY = "docs/ai/sdlc/SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md"
# Coordinating agents that load their definition from docs/ai/orchestrator/ instead of a Skill.
COORDINATORS = {"sdlc-process-orchestrator.agent.md"}
REFERENCE = re.compile(r"`((?:docs|scripts|\.github)[\\/][^`\s]+\.[A-Za-z0-9]+)`")
# Paths that framework documents name but that a framework copy legitimately does not ship.
PRODUCT_OWNED_PREFIXES = ("docs/sdlc-records/", "docs/requirement/", "docs/requirements/", "docs/ai/config/sdlc-project.json",
                          "docs/ai/config/sdlc-installation.json", ".github/copilot-instructions.md")
KNOWN_ABSENT = {
    "docs/tools/ApprovalAlarm.md": "optional local tool, not shipped with the framework",
    "scripts/ApprovalAlarm.ps1": "optional local tool, not shipped with the framework",
}


def check(name, problems, warnings=(), detail=None):
    status = FAIL if problems else WARN if warnings else PASS
    return {"check": name, "status": status, "problems": list(problems), "warnings": list(warnings), "detail": detail}


def manifest_and_changelog(root):
    result = onboarding.manifest_check(root, onboarding.listed_files(root))
    problems = [f"manifest {kind}: {', '.join(result[kind])}" for kind in ("missing", "changed", "unlisted") if result.get(kind)]
    if not result["present"]:
        problems.append("framework manifest missing or not sdlc-framework-manifest/1")
    entries = onboarding.parse_changelog(root)
    versions = list(entries)
    version = result.get("framework_version")
    if version not in entries:
        problems.append(f"no {onboarding.CHANGELOG_PATH} entry for manifest version {version}")
    elif versions[0] != version:
        problems.append(f"newest changelog entry {versions[0]} is not the manifest version {version}")
    ordered = [tuple(int(p) for p in v.split(".")) for v in versions]
    if ordered != sorted(ordered, reverse=True) or len(set(ordered)) != len(ordered):
        problems.append("changelog entries must be unique and newest first")
    for item, entry in entries.items():
        if entry["class"] not in policy_tool.VERSION_CLASSES or not entry["upgrade_from"]:
            problems.append(f"changelog {item}: Class and Upgrade from required")
    compatibility = result.get("compatibility") or {}
    if compatibility.get("supported_schemas") != onboarding.SUPPORTED_SCHEMAS:
        problems.append("manifest compatibility.supported_schemas differs from the current tools")
    if version in entries and compatibility.get("class") != entries[version]["class"]:
        problems.append("manifest compatibility.class differs from the changelog")
    return check("manifest-and-changelog", problems, detail={"version": version})


def policy(root):
    try:
        loaded = policy_tool.load(root)
    except policy_tool.PolicyError as error:
        return check("policy", [str(error)]), None
    return check("policy", policy_tool.validate(loaded)), loaded


def floor_controls(root, loaded):
    text = (root / TRACEABILITY).read_text(encoding="utf-8") if (root / TRACEABILITY).is_file() else ""
    problems = [f"{fid} is not stated in {TRACEABILITY}" for fid in policy_tool.FLOOR_IDS if not re.search(rf"\b{fid}\b", text)]
    if loaded is not None:
        floor = {item.get("id") for item in loaded.get("mandatory_floor", []) if isinstance(item, dict)}
        problems += [f"{fid} missing from policy floor" for fid in policy_tool.FLOOR_IDS if fid not in floor]
    return check("floor-controls", problems)


def agent_skills(root):
    problems, warnings = [], []
    owned = set(onboarding.framework_files(onboarding.listed_files(root), root))
    for agent in sorted((root / ".github/agents").glob("*.agent.md")):
        if agent.relative_to(root).as_posix() not in owned:
            continue
        text = agent.read_text(encoding="utf-8")
        skills = [s.replace("\\", "/") for s in re.findall(r"\.github[\\/]skills[\\/][^`\s]+[\\/]SKILL\.md", text)]
        skills += [f".github/skills/{name}/SKILL.md" for name in re.findall(r"`([a-z0-9-]+)` Skill", text)]
        if not skills and agent.name not in COORDINATORS:
            warnings.append(f"{agent.name} names no skill")
        problems += [f"{agent.name}: {s} not found" for s in sorted(set(skills)) if not (root / s).is_file()]
    return check("agent-skills", problems, warnings)


def references(root):
    files = [p for p in onboarding.framework_files(onboarding.listed_files(root), root) if p.endswith(".md")]
    problems, known = [], set()
    for path in files:
        for match in REFERENCE.findall((root / path).read_text(encoding="utf-8")):
            target = match.replace("\\", "/")
            if any(ch in target for ch in "<>*{}") or target.startswith(PRODUCT_OWNED_PREFIXES):
                continue
            if target in KNOWN_ABSENT:
                known.add(target)
            elif not (root / target).exists():
                problems.append(f"{path}: `{match}` does not resolve")
    warnings = [f"{target}: {KNOWN_ABSENT[target]}" for target in sorted(known) if not (root / target).exists()]
    return check("references", sorted(set(problems)), warnings, detail={"documents": len(files)})


AUDIT_SKILL = ".github/skills/sdlc-governance-audit/SKILL.md"
# Integration points of the framework DIRECT_EDIT route (Traceability §47); each must exist and contain its markers.
DIRECT_EDIT_MARKERS = {
    TRACEABILITY: ["## 47. Framework Change Routes and Direct Edit", "### 47.3 Complete Audit and correction loop",
                   "### 47.4 Adoption, versioning and product isolation"],
    AUDIT_SKILL: ["## 4.1 Complete Audit after DIRECT_EDIT", "DIRECT_EDIT is never eligible for scoped mode",
                  "**Framework Direct Edit extension**"],
    ".github/agents/framework-direct-edit.agent.md": [".github/skills/framework-direct-edit/SKILL.md", "GOVERNED"],
    ".github/skills/framework-direct-edit/SKILL.md": ["docs/ai/guidelines/FRAMEWORK_DIRECT_EDIT_GUIDELINES.md",
                                                       "docs/ai/prompts/FRAMEWORK_DIRECT_EDIT_PROMPT.md",
                                                       "docs/ai/request/FRAMEWORK_DIRECT_EDIT_REQUEST.md"],
    "docs/ai/guidelines/FRAMEWORK_DIRECT_EDIT_GUIDELINES.md": ["CANDIDATE - AUDIT PENDING",
                                                               "AUDITED CANDIDATE - ADOPTION PENDING"],
    "docs/ai/prompts/FRAMEWORK_DIRECT_EDIT_PROMPT.md": ["GOVERNED"],
    "docs/ai/request/FRAMEWORK_DIRECT_EDIT_REQUEST.md": ["Explicit route"],
    ".github/instructions/framework-maintenance.instructions.md": ["DIRECT_EDIT", "GOVERNED"],
}


def direct_edit_route(root):
    problems = []
    for path, markers in DIRECT_EDIT_MARKERS.items():
        target = root / path
        if not target.is_file():
            problems.append(f"{path} is missing")
            continue
        text = target.read_text(encoding="utf-8")
        problems += [f"{path}: missing '{marker}'" for marker in markers if marker not in text]
    return check("direct-edit-route", problems)


def compatibility_fixtures(root):
    problems, counted = [], {}
    base = root / FIXTURES
    for path in sorted(base.glob("*/*.json")):
        group = path.parent.name
        relative = str(PurePosixPath(*path.relative_to(root).parts))
        counted[group] = counted.get(group, 0) + 1
        try:
            if group == "sdlc-evidence-1":
                errors = evidence.validate(root, relative)
            elif group == "sdlc-governance-2":
                entry = evidence.normalize(relative, path.read_bytes())
                errors = [] if entry["core"] and entry["record_type"] in evidence.RECORD_TYPES and not entry["error"] \
                    else [f"not read as a {records.VERSION} core record"]
            elif group == "project-config-1":
                records.check_config(records.load(path.read_bytes()))
                errors = []
            else:
                errors = [f"unknown fixture group {group}"]
        except records.Invalid as error:
            errors = [str(error)]
        problems += [f"{relative}: {error}" for error in errors]
    if not counted:
        problems.append(f"no compatibility fixtures under {FIXTURES}")
    return check("compatibility-fixtures", problems, detail=counted)


def run(root):
    root = Path(root)
    policy_result, loaded = policy(root)
    results = [manifest_and_changelog(root), policy_result, floor_controls(root, loaded), agent_skills(root),
               references(root), direct_edit_route(root), compatibility_fixtures(root)]
    worst = FAIL if any(r["status"] == FAIL for r in results) else WARN if any(r["status"] == WARN for r in results) else PASS
    return {"advisory": "Regression result only; not an audit, verification, approval or adoption.", "status": worst, "checks": results}


def render(result):
    lines = [f"# SDLC framework regression: {result['status']}", "", result["advisory"], "", "| Check | Status | Notes |", "|---|---|---|"]
    for item in result["checks"]:
        notes = "; ".join(item["problems"] + item["warnings"]) or "-"
        lines.append(f"| {item['check']} | {item['status']} | {notes.replace('|', '/')} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repository", default=".", help="Repository root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("run", help="Run all regression checks")
    command.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args(argv)
    result = run(Path(args.repository).resolve())
    sys.stdout.write(json.dumps(result, indent=2) + "\n" if args.format == "json" else render(result))
    return 1 if result["status"] == FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
