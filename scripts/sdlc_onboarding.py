"""Read-only repository onboarding aid: capability discovery, adoption gate assessment,
consolidated onboarding report, project-config proposal and framework manifest.

Advisory only. Evidence detected by this tool is not validation, approval, adoption,
stage-start or authority; each stage actor re-establishes its own preconditions.
The only write is ``manifest --write``, intended for framework maintainers.
"""

import argparse
import fnmatch
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import subprocess
import sys
import uuid


_SPEC = importlib.util.spec_from_file_location("governance_records", Path(__file__).resolve().parent / "governance_records.py")
records = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(records)

MANIFEST_PATH = "docs/ai/FRAMEWORK_MANIFEST.json"
MANIFEST_SCHEMA = "sdlc-framework-manifest/1"
CHANGELOG_PATH = "docs/ai/CHANGELOG.md"
SUPPORTED_SCHEMAS = {
    "framework-manifest": ["sdlc-framework-manifest/1"],
    "project-config": [1],
    "sdlc-policy": ["sdlc-policy/2"],
    "sdlc-evidence": ["sdlc-evidence/1"],
    "governance-records": ["sdlc-governance/2"],
}
CONFIG_PATH = "docs/ai/config/sdlc-project.json"
INSTALLATION_PATH = "docs/ai/config/sdlc-installation.json"
INSTALLATION_SCHEMA = "sdlc-installation/1"
GOVERNANCE_ROOT = "docs/sdlc-records/governance"
PRODUCT_ROOT = "docs/sdlc-records/product"
MASTERS = (
    "docs/ai/sdlc/SDLC_GOVERNANCE.md",
    "docs/ai/sdlc/SDLC_ARTIFACT_GOVERNANCE.md",
    "docs/ai/sdlc/SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md",
)
FRAMEWORK_PATTERNS = (
    "docs/ai/sdlc/*.md", "docs/ai/guidelines/*.md", "docs/ai/prompts/*.md", "docs/ai/request/*.md",
    "docs/ai/contracts/*.md", "docs/ai/policy/*.json", "docs/ai/orchestrator/*.md", "docs/ai/config/sdlc-project.template.json",
    "docs/ai/QUICKSTART.md", "docs/ai/INSTALL.md",
    ".github/agents/*.agent.md", ".github/skills/*/SKILL.md",
    ".github/instructions/framework-maintenance.instructions.md",
    "docs/ai/CHANGELOG.md", ".github/workflows/sdlc-framework-checks.yml",
    "scripts/governance_records.py", "scripts/sdlc_onboarding.py", "scripts/sdlc_evidence.py", "scripts/sdlc_policy.py",
    "scripts/sdlc_upgrade.py", "scripts/sdlc_regression.py", "scripts/sdlc_metrics.py", "scripts/sdlc_install.py",
    "scripts/tests/test_*.py", "scripts/tests/fixtures/compat/*/*.json",
)
STACK_MARKERS = {
    "package.json": "Node.js", "tsconfig.json": "TypeScript", "pyproject.toml": "Python",
    "requirements.txt": "Python", "setup.py": "Python", "*.csproj": ".NET", "*.sln": ".NET",
    "go.mod": "Go", "pom.xml": "Java (Maven)", "build.gradle": "JVM (Gradle)", "build.gradle.kts": "JVM (Gradle)",
    "Cargo.toml": "Rust", "Gemfile": "Ruby", "composer.json": "PHP", "Dockerfile": "Containers",
    "docker-compose.yml": "Containers", "compose.yaml": "Containers", "*.tf": "Terraform", "*.bicep": "Bicep",
    "azure.yaml": "Azure Developer CLI",
}
CI_MARKERS = (".github/workflows/*.yml", ".github/workflows/*.yaml", "azure-pipelines.yml", ".gitlab-ci.yml", "Jenkinsfile")
BASELINE_FILES = (
    ".gitignore", ".gitattributes", ".editorconfig", "CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS",
    "SECURITY.md", ".github/pull_request_template.md",
)
INSTRUCTIONS = ".github/copilot-instructions.md"

EVIDENCE = "EVIDENCE PRESENT"
ATTENTION = "ATTENTION REQUIRED"
HUMAN = "HUMAN DECISION PENDING"
NOT_STARTED = "NOT STARTED"
WAITING = "WAITING ON PREDECESSOR"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def repository_id(origin):
    if not origin:
        return None
    for prefix in ("https://github.com/", "git@github.com:"):
        if origin.startswith(prefix):
            value = origin[len(prefix):]
            return value[:-4] if value.endswith(".git") else value
    return None


def listed_files(root):
    output = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True
    )
    if output.returncode != 0:
        return sorted(
            str(PurePosixPath(*path.relative_to(root).parts))
            for path in Path(root).rglob("*") if path.is_file() and ".git" not in path.parts
        )
    return sorted(item for item in output.stdout.decode("utf-8").split("\0") if item)


def matches(path, pattern):
    if "/" not in pattern:
        return fnmatch.fnmatchcase(PurePosixPath(path).name, pattern)
    return fnmatch.fnmatchcase(path, pattern) and path.count("/") == pattern.count("/")


def installation_metadata(root):
    path = Path(root) / INSTALLATION_PATH
    if not path.exists():
        return None
    value = read_json(path)
    if (not isinstance(value, dict) or value.get("schema") != INSTALLATION_SCHEMA
            or value.get("mode") != "repository-local-copy"
            or not re.fullmatch(r"[0-9a-f]{64}", str(value.get("manifest_sha256", "")))
            or not all(isinstance(value.get(key), str) and value[key]
                       for key in ("product_repository", "source_repository"))
            or not isinstance(value.get("preserved_paths"), list)
            or not all(isinstance(p, str) and p in framework_files([p]) for p in value["preserved_paths"])):
        raise ValueError(f"{INSTALLATION_PATH}: invalid installation metadata; inspect before proceeding")
    return value


def framework_files(files, root=None):
    preserved = set()
    if root is not None:
        metadata = installation_metadata(root)
        if metadata:
            preserved.update(metadata["preserved_paths"])
    return sorted(path for path in files if path != MANIFEST_PATH and path not in preserved
                  and any(matches(path, p) for p in FRAMEWORK_PATTERNS))


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def config_status(root, repo):
    path = Path(root) / CONFIG_PATH
    if not path.exists():
        return {"present": False, "valid": False, "error": "missing", "matches_origin": False}
    try:
        config = records.project_config(root)
    except records.Invalid as error:
        return {"present": True, "valid": False, "error": str(error), "matches_origin": False, "sha256": sha256(path)}
    return {
        "present": True, "valid": True, "sha256": sha256(path), "project": config["project"],
        "matches_origin": repo is not None and config["project"]["repository"].casefold() == repo.casefold(),
        "requirements_directory": config.get("requirements", {}).get("source_directory"),
        "framework": config.get("framework"),
    }


def manifest_check(root, files):
    path = Path(root) / MANIFEST_PATH
    manifest = read_json(path)
    if not isinstance(manifest, dict) or manifest.get("schema") != MANIFEST_SCHEMA:
        return {"present": path.exists(), "valid": False, "missing": [], "changed": [], "unlisted": []}
    listed = {item["path"]: item["sha256"] for item in manifest.get("files", [])}
    missing = sorted(p for p in listed if not (Path(root) / p).is_file())
    changed = sorted(p for p in listed if p not in missing and sha256(Path(root) / p) != listed[p])
    try:
        metadata = installation_metadata(root)
    except ValueError as error:
        return {"present": True, "valid": False, "missing": missing, "changed": changed, "unlisted": [],
                "error": str(error)}
    # A receipt can exclude only pre-existing, non-manifest product extensions.
    metadata_valid = not metadata or (metadata["manifest_sha256"] == sha256(path)
                                     and metadata["product_repository"] == repository_id(git(root, "remote", "get-url", "origin"))
                                     and not set(metadata["preserved_paths"]) & set(listed))
    unlisted = sorted(set(framework_files(files, root)) - set(listed))
    return {
        "present": True, "valid": not (missing or changed or unlisted),
        "framework_version": manifest.get("framework_version"), "sha256": sha256(path),
        "compatibility": manifest.get("compatibility"),
        "missing": missing, "changed": changed, "unlisted": unlisted,
        "installation": metadata,
        **({"valid": False, "error": "installation metadata does not match the installed manifest"}
           if not metadata_valid else {}),
    }


def pin_status(config, manifest):
    """Compare the project's adopted framework pin with the installed manifest (advisory)."""
    pin = config.get("framework") if config.get("valid") else None
    if not pin:
        return {"recorded": False, "state": "NOT RECORDED"}
    same = pin["version"] == manifest.get("framework_version") and pin["manifest_sha256"] == manifest.get("sha256")
    return {"recorded": True, "version": pin["version"], "manifest_sha256": pin["manifest_sha256"],
            "state": "MATCHES INSTALLED" if same else "DIFFERS FROM INSTALLED"}


def parse_changelog(root):
    """Return {version: {"class", "upgrade_from", "breaking_changes"}} from docs/ai/CHANGELOG.md."""
    path = Path(root) / CHANGELOG_PATH
    if not path.is_file():
        return {}
    entries, current = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        heading = re.match(r"^## \[(\d+\.\d+\.\d+)\]", line)
        if heading:
            current = entries.setdefault(heading.group(1), {"class": None, "upgrade_from": None, "breaking_changes": []})
            continue
        if current is None:
            continue
        item = re.match(r"^- (Class|Upgrade from|Breaking changes): (.+)$", line.strip())
        if item:
            key, value = item.groups()
            if key == "Class":
                current["class"] = value.strip()
            elif key == "Upgrade from":
                current["upgrade_from"] = value.strip()
            elif value.strip().casefold() != "none":
                current["breaking_changes"] = [part.strip() for part in value.split(";") if part.strip()]
    return entries


def discover(root):
    """Build the read-only repository capability profile shared by all onboarding stages."""
    root = Path(root).resolve()
    files = listed_files(root)
    origin = git(root, "remote", "get-url", "origin")
    repo = repository_id(origin)
    status = git(root, "status", "--porcelain=v1")
    stacks = sorted({label for pattern, label in STACK_MARKERS.items() for path in files if matches(path, pattern)})
    config = config_status(root, repo)
    manifest = manifest_check(root, files)
    requirements_dir = (config.get("requirements_directory") or "docs\\requirement").replace("\\", "/").rstrip("/") + "/"
    return {
        "repository": {
            "root": str(root), "origin": origin, "id": repo, "head": git(root, "rev-parse", "HEAD"),
            "branch": git(root, "rev-parse", "--abbrev-ref", "HEAD"), "clean": status == "",
        },
        "tooling": {
            "python": platform.python_version(), "os": platform.system(),
            "helper_supported": os.name == "nt" and sys.version_info[:2] == (3, 14),
            "git": shutil.which("git") is not None, "gh": shutil.which("gh") is not None,
        },
        "framework": {
            "masters": [{"path": m, "present": (root / m).is_file(), "sha256": sha256(root / m) if (root / m).is_file() else None} for m in MASTERS],
            "manifest": manifest,
            "installation": manifest.get("installation"),
            "pin": pin_status(config, manifest),
        },
        "config": config,
        "records": {
            "governance_root": (root / GOVERNANCE_ROOT).is_dir(),
            "product_root": (root / PRODUCT_ROOT).is_dir(),
        },
        "project": {
            "stacks": stacks,
            "ci": sorted(p for p in files if any(matches(p, c) for c in CI_MARKERS)),
            "baseline_files": {name: (root / name).is_file() for name in BASELINE_FILES},
            "instructions": {"present": (root / INSTRUCTIONS).is_file(), "sha256": sha256(root / INSTRUCTIONS) if (root / INSTRUCTIONS).is_file() else None},
            "requirements": [p for p in files if p.startswith(requirements_dir)],
            "tracked_file_count": len(files),
        },
    }


def _field(record, key):
    if not isinstance(record, dict):
        return None
    value = record.get(key)
    if value is None and isinstance(record.get("payload"), dict):
        value = record["payload"].get(key)
    return value


def scan_records(root):
    """Collect process results and human-gate decisions from both persistence roots (tolerant of format)."""
    found = {"results": [], "attempts": [], "decisions": []}
    for base in (GOVERNANCE_ROOT, PRODUCT_ROOT):
        directory = Path(root) / base
        if not directory.is_dir():
            continue
        for path in directory.glob("*/attempts/*/*.json"):
            kind = "results" if path.name == "result.json" else "attempts" if path.name == "attempt.json" else None
            record = read_json(path) if kind else None
            if record is not None:
                found[kind].append({
                    "path": path.relative_to(root).as_posix(), "work_id": _field(record, "work_id"),
                    "process": str(_field(record, "process") or ""), "outcome": str(_field(record, "outcome") or ""),
                    "status": str(_field(record, "status") or ""), "text": json.dumps(record).upper(),
                })
        for path in directory.glob("*/human-gates/*/decisions/*.json"):
            record = read_json(path)
            if record is not None:
                found["decisions"].append({
                    "path": path.relative_to(root).as_posix(), "gate_type": str(_field(record, "gate_type") or "").upper(),
                    "decision": str(_field(record, "decision") or "").upper(),
                })
    return found


def _results(found, process, phase=None):
    hits = [r for r in found["results"] if process.casefold() in r["process"].casefold()]
    return [r for r in hits if phase is None or phase in r["text"]]


def _decision(found, *keywords):
    return [d for d in found["decisions"] if any(k in d["gate_type"] for k in keywords)]


def _gate(gate_id, title, status, detail, agent=None, evidence=None):
    return {"id": gate_id, "title": title, "status": status, "detail": detail, "agent": agent, "evidence": evidence or []}


def assess(root, profile=None):
    """Evaluate the ordered onboarding gates from durable evidence; advisory only."""
    profile = profile or discover(root)
    found = scan_records(root)
    gates = []
    manifest = profile["framework"]["manifest"]
    masters_ok = all(m["present"] for m in profile["framework"]["masters"])
    if masters_ok and manifest["valid"]:
        gates.append(_gate("G1", "Framework installed and intact", EVIDENCE, "Manifest matches installed framework files."))
    else:
        if not masters_ok:
            detail = "Master files missing."
        elif not manifest["present"]:
            detail = "docs/ai/FRAMEWORK_MANIFEST.json missing."
        else:
            detail = "Installed framework differs from manifest: " + json.dumps({k: manifest[k] for k in ("missing", "changed", "unlisted")})
        gates.append(_gate("G1", "Framework installed and intact", ATTENTION, detail + " See docs/ai/INSTALL.md."))
    config = profile["config"]
    if config["valid"] and config["matches_origin"]:
        gates.append(_gate("G2", "Project configuration", EVIDENCE, "docs/ai/config/sdlc-project.json is valid and matches origin."))
    else:
        gates.append(_gate("G2", "Project configuration", ATTENTION, "Create or correct docs/ai/config/sdlc-project.json (run `propose-config`); error: " + str(config.get("error") or "repository does not match origin"), "Repository Onboarding"))

    audits = _results(found, "Governance Audit")
    attempts = [a for a in found["attempts"] if "governance audit" in a["process"].casefold()]
    if attempts or audits:
        gates.append(_gate("G3", "First-use governance bootstrap", EVIDENCE, "Governance Audit attempt records exist; the actor validates the bootstrap decision.", evidence=[a["path"] for a in attempts[:3]]))
    else:
        gates.append(_gate("G3", "First-use governance bootstrap", HUMAN, "Post the bootstrap decision (copy-ready text below) as a GitHub comment, then give a fresh stage-start.", "SDLC Governance Audit"))
    consistent = [a for a in audits if a["outcome"] == "CONSISTENT"]
    if consistent:
        gates.append(_gate("G4", "Complete Governance Audit", EVIDENCE, "A CONSISTENT Audit result exists.", evidence=[a["path"] for a in consistent[-1:]]))
    elif audits:
        gates.append(_gate("G4", "Complete Governance Audit", ATTENTION, "Latest Audit outcome is not CONSISTENT; remediate findings then re-audit.", "SDLC Governance Remediation", [a["path"] for a in audits[-1:]]))
    else:
        gates.append(_gate("G4", "Complete Governance Audit", NOT_STARTED, "Run the complete Governance Audit under the bootstrap authorization.", "SDLC Governance Audit"))
    adoption = _decision(found, "BASELINE ADOPTION", "MASTER-BASELINE", "MASTER BASELINE")
    gates.append(_gate("G5", "Master-baseline adoption", EVIDENCE if adoption else HUMAN,
                       "Recorded Human baseline-adoption decision found." if adoption else "Human adopts the exact three Master fingerprints after a CONSISTENT Audit.",
                       None, [d["path"] for d in adoption]))
    root_adoption = _decision(found, "PRODUCT ROOT", "PRODUCT-ROOT", "ROOT ADOPTION")
    gates.append(_gate("G6", "Product persistence-root adoption", EVIDENCE if root_adoption else HUMAN,
                       "Recorded product-root adoption decision found." if root_adoption else "Human adopts docs/sdlc-records/product/ before any product record.",
                       None, [d["path"] for d in root_adoption]))
    portability = _results(found, "Portability Assessment")
    gates.append(_gate("G7", "Portability Assessment", EVIDENCE if portability else NOT_STARTED,
                       "Assessment result exists." if portability else "Run the Portability Assessment using the capability profile as target evidence.",
                       None if portability else "SDLC Portability Assessment", [p["path"] for p in portability[-1:]]))
    blockers = _decision(found, "BLOCKER", "PORTABILITY")
    gates.append(_gate("G8", "Portability blocker dispositions", EVIDENCE if blockers else HUMAN,
                       "Recorded Human blocker disposition found." if blockers else "Human records a decision on every recommended possible blocker (or confirms none).",
                       None, [d["path"] for d in blockers]))
    baseline = _results(found, "Repository Baseline Setup", "PHASE-1")
    gates.append(_gate("G9", "Repository Baseline Setup - Phase 1", EVIDENCE if baseline else NOT_STARTED,
                       "Phase 1 result exists." if baseline else "Run Repository Baseline Setup Phase 1.",
                       None if baseline else "Repository Baseline Setup", [b["path"] for b in baseline[-1:]]))
    instructions = [r for r in _results(found, "Project Instructions Setup", "PHASE-1") if r["outcome"] in {"INSTRUCTIONS APPLIED", "WAIVED"}]
    gates.append(_gate("G10", "Project Instructions Setup - Phase 1", EVIDENCE if instructions else NOT_STARTED,
                       "INSTRUCTIONS APPLIED or WAIVED result exists." if instructions else "Run Project Instructions Setup Phase 1.",
                       None if instructions else "Project Instructions Setup", [i["path"] for i in instructions[-1:]]))

    current = next((g for g in gates if g["status"] != EVIDENCE), None)
    for gate in gates[gates.index(current) + 1:] if current else []:
        if gate["status"] in {NOT_STARTED, HUMAN}:
            gate["status"] = WAITING
    if current is None:
        outcome, next_action = "ONBOARDING COMPLETE", "Begin the product lifecycle: invoke the SDLC Process Orchestrator (or Requirement Analysis) with a fresh stage-start."
    else:
        outcome = {ATTENTION: "ATTENTION REQUIRED", HUMAN: "HUMAN DECISION PENDING"}.get(current["status"], "STAGE PENDING")
        next_action = f"{current['id']} {current['title']}: {current['detail']}" + (f" Agent: {current['agent']}." if current["agent"] else "")
    return {"outcome": outcome, "current_gate": current["id"] if current else None, "next_action": next_action, "gates": gates}


def candidate_work_id(root, prefix):
    while True:
        candidate = f"{prefix}-{uuid.uuid4()}"
        if not any(candidate in p.name for base in (GOVERNANCE_ROOT, PRODUCT_ROOT) if (Path(root) / base).is_dir() for p in (Path(root) / base).rglob("*")):
            return candidate


def bootstrap_text(profile, work_id):
    masters = "\n".join(f"- {m['path']}: SHA-256 {m['sha256']}" for m in profile["framework"]["masters"])
    repo = profile["repository"]
    return f"""HUMAN GOVERNANCE DECISION — ONE-TIME FIRST-USE BOOTSTRAP

Decision: I AUTHORIZE the one-time bootstrap and ADOPT the specified governance persistence root for this repository state.
Canonical repository: {repo['id']}
Authorized repository state: {repo['head']}
Master Governance fingerprints:
{masters}
Governance record root: docs/sdlc-records/governance/
Stable Work ID: {work_id}
Authorized approval-evidence location: [this issue/PR URL; the comment permalink is captured in the first attempt record]
Resolution/validation method: Resolve this comment via the GitHub UI or `gh api`; verify author is a repository owner/admin, timestamp, unedited content, and that every value above matches the repository state.
Designated initial actor: SDLC Governance Audit agent (.github/agents/sdlc-governance-audit.agent.md)
Authorized stage: complete Governance Audit only
Authorized initial publication: the designated actor's own first attempt.json and permitted actor-owned audit records under the governance root, referencing this decision
Scope and limits: one-time authorization for this repository state and Work ID only. This does not authorize remediation, source changes, change approval, verification, review, another process start, or baseline adoption. Any repository-state, Master-fingerprint, actor, root, Work ID, or scope mismatch invalidates this authorization."""


def report(root):
    """Render the consolidated onboarding report as Markdown (no writes)."""
    profile = discover(root)
    assessment = assess(root, profile)
    repo, tooling, project = profile["repository"], profile["tooling"], profile["project"]
    lines = [
        "# Repository Onboarding Report", "",
        "> Advisory. Detected evidence is not validation, approval, adoption or a stage-start. Each stage actor re-checks its own preconditions; only the authorized human decides.", "",
        "## Summary", "",
        f"- Outcome: **{assessment['outcome']}**",
        f"- Current gate: {assessment['current_gate'] or 'none'}",
        f"- Next permitted action: {assessment['next_action']}", "",
        "## Repository capability profile", "",
        f"- Repository: `{repo['id']}` ({repo['origin']})",
        f"- HEAD / branch: `{repo['head']}` / `{repo['branch']}`; working tree clean: {repo['clean']}",
        f"- Tooling: Python {tooling['python']} on {tooling['os']} (governance helper supported: {tooling['helper_supported']}); git: {tooling['git']}; gh: {tooling['gh']}",
        f"- Detected stacks: {', '.join(project['stacks']) or 'none detected'}",
        f"- CI definitions: {', '.join(project['ci']) or 'none'}",
        f"- Baseline files present: {', '.join(k for k, v in project['baseline_files'].items() if v) or 'none'}",
        f"- Baseline files absent: {', '.join(k for k, v in project['baseline_files'].items() if not v) or 'none'}",
        f"- Project instructions: {'present' if project['instructions']['present'] else 'absent'}",
        f"- Requirement sources: {', '.join(project['requirements']) or 'none'}",
        f"- Project configuration: {'valid' if profile['config']['valid'] else 'INVALID/MISSING'}; matches origin: {profile['config']['matches_origin']}",
        f"- Framework manifest: {'intact' if profile['framework']['manifest']['valid'] else 'missing or differs'} (version {profile['framework']['manifest'].get('framework_version')})",
        f"- Adopted framework pin (sdlc-project.json `framework`): {profile['framework']['pin']['state']}"
        + (f" (version {profile['framework']['pin']['version']})" if profile['framework']['pin']['recorded'] else ""), "",
        "## Onboarding gates", "",
        "| Gate | Title | Status | Detail | Agent |", "|---|---|---|---|---|",
    ]
    for gate in assessment["gates"]:
        detail = gate["detail"].replace("|", "\\|") + ("".join(f"<br>`{e}`" for e in gate["evidence"]))
        lines.append(f"| {gate['id']} | {gate['title']} | {gate['status']} | {detail} | {gate['agent'] or ''} |")
    warnings = []
    installation = profile["framework"].get("installation")
    if installation:
        lines += ["", "## Installation provenance", "",
                  f"- Mode: repository-local-copy; source: {installation['source_repository']}",
                  f"- Source commit: {installation.get('source_commit') or 'uncommitted source candidate'}",
                  f"- Manifest SHA-256: {installation['manifest_sha256']}",
                  "- Provenance is not an Audit, adoption or a framework pin."]
    if profile["framework"]["manifest"].get("error"):
        warnings.append(profile["framework"]["manifest"]["error"])
    if not repo["clean"]:
        warnings.append("Working tree is not clean; the bootstrap authorization requires a clean tree at the authorized commit.")
    if not tooling["helper_supported"]:
        warnings.append("Governance record helper requires CPython 3.14 on Windows; publication will stop until available.")
    if not tooling["gh"]:
        warnings.append("GitHub CLI not found; decision-maker authority must be validated in the GitHub UI.")
    if warnings:
        lines += ["", "## Warnings", ""] + [f"- {w}" for w in warnings]
    if assessment["current_gate"] == "G3":
        work_id = candidate_work_id(root, "gov-audit-bootstrap")
        lines += ["", "## Copy-ready bootstrap decision", "",
                  "Pre-checked against both record roots; this check does not reserve the Work ID. Post as an authenticated comment in the canonical repository.", "",
                  "```text", bootstrap_text(profile, work_id), "```"]
    return "\n".join(lines) + "\n"


def propose_config(root):
    repo = repository_id(git(root, "remote", "get-url", "origin"))
    name = repo.split("/", 1)[1] if repo else "<ProductName>"
    proposal = {
        "config_version": records.CONFIG_VERSION,
        "project": {"name": name, "repository": repo or "<owner>/<repository>", "local_state_namespace": "".join(c for c in name if c.isalnum() or c in "_.-") or "<ProductName>"},
        "requirements": {"source_directory": "docs\\requirement"},
    }
    manifest = manifest_check(root, listed_files(root))
    if manifest["valid"] and manifest.get("framework_version"):
        proposal["framework"] = {"version": manifest["framework_version"], "manifest_sha256": manifest["sha256"]}
    return proposal


class ReleaseError(Exception):
    pass


def build_manifest(root, version):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version or ""):
        raise ReleaseError("framework version must be MAJOR.MINOR.PATCH")
    entry = parse_changelog(root).get(version)
    if not entry or entry["class"] not in ("MAJOR", "MINOR", "PATCH") or not entry["upgrade_from"]:
        raise ReleaseError(f"{CHANGELOG_PATH} needs an entry '## [{version}]' with '- Class:' and '- Upgrade from:' lines")
    files = framework_files(listed_files(root), root)
    return {
        "schema": MANIFEST_SCHEMA, "framework_version": version,
        "compatibility": {
            "class": entry["class"], "upgrade_from": entry["upgrade_from"],
            "breaking_changes": entry["breaking_changes"], "supported_schemas": SUPPORTED_SCHEMAS,
            "window": "current-and-previous-major",
        },
        "files": [{"path": p, "sha256": sha256(Path(root) / p)} for p in files],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repository", default=".", help="Repository root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("discover", help="Print the repository capability profile (JSON)")
    commands.add_parser("assess", help="Print onboarding gate assessment (JSON)")
    commands.add_parser("report", help="Print the consolidated onboarding report (Markdown)")
    commands.add_parser("propose-config", help="Print a proposed docs/ai/config/sdlc-project.json (no write)")
    manifest = commands.add_parser("manifest", help="Verify (default) or write the framework manifest")
    manifest.add_argument("--write", action="store_true", help="Framework maintainers only: write docs/ai/FRAMEWORK_MANIFEST.json")
    manifest.add_argument("--framework-version", help="Version label recorded by --write")
    args = parser.parse_args(argv)
    root = Path(args.repository).resolve()
    if args.command == "discover":
        print(json.dumps(discover(root), indent=2))
    elif args.command == "assess":
        print(json.dumps(assess(root), indent=2))
    elif args.command == "report":
        sys.stdout.write(report(root))
    elif args.command == "propose-config":
        print(json.dumps(propose_config(root), indent=2))
    elif args.write:
        if not args.framework_version:
            parser.error("--write requires --framework-version")
        try:
            data = json.dumps(build_manifest(root, args.framework_version), indent=2) + "\n"
        except ReleaseError as error:
            parser.error(str(error))
        (root / MANIFEST_PATH).write_bytes(data.encode("utf-8"))
        print(json.dumps({"written": MANIFEST_PATH, "sha256": hashlib.sha256(data.encode("utf-8")).hexdigest()}))
    else:
        result = manifest_check(root, listed_files(root))
        print(json.dumps(result, indent=2))
        return 0 if result["valid"] else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
