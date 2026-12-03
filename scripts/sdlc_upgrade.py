"""Read-only framework upgrade aid (SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md §46).

Plans an upgrade from the installed framework to a candidate framework copy, checks record and
configuration compatibility, reports the framework pin of each Work ID and resolves pinned
definitions from git, verified against the pinned manifest. Nothing is written.

Output is advisory. It is not Human Framework Upgrade Approval or Adoption, verification,
an audit or a stage-start, and it never migrates in-flight work.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys


def _load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


onboarding = _load("sdlc_onboarding")
evidence = _load("sdlc_evidence")

SEMVER = re.compile(r"(\d+)\.(\d+)\.(\d+)")


class PinError(Exception):
    pass


def version_tuple(value):
    match = SEMVER.fullmatch(str(value or ""))
    return tuple(int(part) for part in match.groups()) if match else None


def git_bytes(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    return result.stdout if result.returncode == 0 else None


def manifest_at(root, commit):
    """Return (manifest dict, raw sha256) for the manifest committed at ``commit``, or (None, None)."""
    raw = git_bytes(root, "show", f"{commit}:{onboarding.MANIFEST_PATH}")
    if raw is None:
        return None, None
    try:
        return json.loads(raw.decode("utf-8-sig")), hashlib.sha256(raw).hexdigest()
    except ValueError:
        return None, None


def installed(root):
    root = Path(root)
    check = onboarding.manifest_check(root, onboarding.listed_files(root))
    manifest = onboarding.read_json(root / onboarding.MANIFEST_PATH) or {}
    return check, {item["path"]: item["sha256"] for item in manifest.get("files", []) if isinstance(item, dict)}


def schema_compatibility(root, supported):
    """Compare the repository's config and record schemas with a framework's supported_schemas."""
    root = Path(root)
    if not supported:
        return {"compatible": False, "record_schemas": {},
                "issues": ["framework manifest has no compatibility.supported_schemas (framework before 2.4.0)"]}
    issues = []
    config = onboarding.read_json(root / onboarding.CONFIG_PATH)
    if isinstance(config, dict) and config.get("config_version") not in supported.get("project-config", []):
        issues.append(f"{onboarding.CONFIG_PATH}: config_version {config.get('config_version')!r} is not supported")
    accepted = set(supported.get("sdlc-evidence", [])) | set(supported.get("governance-records", []))
    counts = {}
    for entry in evidence.discover(root)["records"]:
        schema = entry["schema"] or "historical (no schema)"
        counts[schema] = counts.get(schema, 0) + 1
        if entry["schema"] and entry["schema"] not in accepted:
            issues.append(f"{entry['path']}: record schema {entry['schema']} is not supported")
    return {"compatible": not issues, "record_schemas": counts, "issues": issues}


def within_window(tool_version, pinned_version):
    tool, pinned = version_tuple(tool_version), version_tuple(pinned_version)
    return bool(tool and pinned) and tool[0] - 1 <= pinned[0] <= tool[0]


def current_pin(root):
    """The pin to record on the first attempt of a new Work ID: installed manifest at a commit."""
    root = Path(root)
    path = root / onboarding.MANIFEST_PATH
    if not path.is_file():
        raise PinError("no framework manifest installed")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    commit = (git_bytes(root, "rev-parse", "HEAD") or b"").decode().strip()
    manifest, committed = manifest_at(root, commit) if commit else (None, None)
    if committed != sha:
        raise PinError("the installed manifest is not committed at HEAD; commit the adopted framework first")
    return {"version": manifest.get("framework_version"), "manifest_sha256": sha, "commit": commit}


def pinned(root, work_id):
    """Recorded pin of a Work ID, or a pin derived from the commit that added its first record."""
    root = Path(root)
    entries = [e for e in evidence.discover(root)["records"] if e["work_id"] == work_id]
    if not entries:
        raise PinError(f"no records for Work ID {work_id}")
    attempts = sorted((e for e in entries if e["kind"] == "attempt"), key=lambda e: (e["created"] or "", e["path"]))
    for attempt in attempts:
        pin = attempt["context"].get("framework")
        if isinstance(pin, dict):
            return {"work_id": work_id, "source": "RECORDED", "record": attempt["path"], **pin}
    first = sorted(entries, key=lambda e: (e["created"] or "", e["path"]))[0]
    log = git_bytes(root, "log", "--diff-filter=A", "--format=%H", "--", first["path"])
    commits = (log or b"").decode().split()
    if not commits:
        raise PinError(f"{first['path']} is not committed; record payload.framework or commit the record first")
    commit = commits[-1]
    manifest, sha = manifest_at(root, commit)
    if manifest is None:
        return {"work_id": work_id, "source": "DERIVED", "record": first["path"], "commit": commit,
                "version": None, "manifest_sha256": None,
                "note": "no framework manifest at that commit (pre-2.0.0); a Human recovery decision is required"}
    return {"work_id": work_id, "source": "DERIVED", "record": first["path"], "commit": commit,
            "version": manifest.get("framework_version"), "manifest_sha256": sha}


def show(root, work_id, path):
    """Return the pinned bytes of a framework file, verified against the pinned manifest."""
    pin = pinned(root, work_id)
    if not pin.get("manifest_sha256"):
        raise PinError(pin.get("note", "pin not resolvable"))
    manifest, sha = manifest_at(root, pin["commit"])
    if sha != pin["manifest_sha256"]:
        raise PinError(f"manifest at {pin['commit']} does not match the pinned SHA-256")
    expected = next((i["sha256"] for i in manifest.get("files", []) if i.get("path") == path), None)
    if expected is None:
        raise PinError(f"{path} is not listed in the pinned manifest {pin['version']}")
    raw = git_bytes(root, "show", f"{pin['commit']}:{path}")
    if raw is None or hashlib.sha256(raw).hexdigest() != expected:
        raise PinError(f"{path} at {pin['commit']} does not match the pinned manifest")
    return pin, raw


def changelog_between(candidate_root, start, end):
    entries = onboarding.parse_changelog(candidate_root)
    low, high = version_tuple(start), version_tuple(end)
    return {v: e for v, e in sorted(entries.items(), key=lambda item: version_tuple(item[0]))
            if low and high and low < version_tuple(v) <= high}


def plan(root, candidate_root):
    root, candidate_root = Path(root), Path(candidate_root)
    current, current_files = installed(root)
    candidate, candidate_files = installed(candidate_root)
    candidate_manifest = onboarding.read_json(candidate_root / onboarding.MANIFEST_PATH) or {}
    compatibility = candidate_manifest.get("compatibility") or {}
    blockers = []
    if not candidate["valid"]:
        blockers.append("candidate framework copy does not match its own manifest")
    if not compatibility:
        blockers.append("candidate manifest has no compatibility block")
    from_version, to_version = current.get("framework_version"), candidate.get("framework_version")
    if version_tuple(from_version) is None:
        blockers.append(f"installed framework version {from_version!r} is not MAJOR.MINOR.PATCH; treat as a fresh install")
    elif version_tuple(to_version) is None or version_tuple(to_version) <= version_tuple(from_version):
        blockers.append(f"candidate {to_version} is not newer than installed {from_version}")
    elif version_tuple(compatibility.get("upgrade_from")) and version_tuple(from_version) < version_tuple(compatibility["upgrade_from"]):
        blockers.append(f"direct upgrade supported only from {compatibility['upgrade_from']}; upgrade stepwise")
    local = sorted(set(current["changed"]) | set(current["missing"]))
    added = sorted(set(candidate_files) - set(current_files))
    removed = sorted(set(current_files) - set(candidate_files))
    changed = sorted(p for p in set(current_files) & set(candidate_files) if current_files[p] != candidate_files[p])
    schemas = schema_compatibility(root, compatibility.get("supported_schemas", {}))
    if not schemas["compatible"]:
        blockers.append("existing configuration or records use schemas the candidate does not support")
    steps = changelog_between(candidate_root, from_version, to_version)
    work = []
    for row in evidence.status_view(evidence.analyse(root))["work_items"]:
        try:
            pin = pinned(root, row["work_id"])
        except PinError as error:
            pin = {"version": None, "note": str(error)}
        work.append({"work_id": row["work_id"], "pinned_version": pin.get("version"), "pin_source": pin.get("source"),
                     "incomplete_attempts": row["incomplete"], "open_gates": row["open_gates"],
                     "candidate_tools_in_window": within_window(to_version, pin.get("version")),
                     "note": pin.get("note")})
    config = onboarding.read_json(root / onboarding.CONFIG_PATH) or {}
    return {
        "advisory": "Upgrade plan only. Requires Human Framework Upgrade Approval, a separate change set, "
                    "regression and compatibility checks, a Governance Audit and Human Framework Upgrade Adoption.",
        "installed_version": from_version, "candidate_version": to_version,
        "class": max((e["class"] for e in steps.values() if e["class"]), key=["PATCH", "MINOR", "MAJOR"].index, default=compatibility.get("class")),
        "masters_changed": sorted(p for p in changed + added + removed if p in onboarding.MASTERS),
        "breaking_changes": {v: e["breaking_changes"] for v, e in steps.items() if e["breaking_changes"]},
        "files": {"added": added, "changed": changed, "removed": removed},
        "locally_modified": local,
        "conflicts_needing_human_decision": sorted(set(local) & set(changed + removed)),
        "config_pin": {"current": config.get("framework"),
                       "proposed": {"version": to_version, "manifest_sha256": candidate.get("sha256")}},
        "schema_compatibility": schemas,
        "work_ids_keep_their_pin": work,
        "blockers": blockers,
        "verdict": "BLOCKED" if blockers else "PLAN READY FOR HUMAN DECISION",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repository", default=".", help="Repository root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("plan", help="Plan an upgrade to a candidate framework copy (JSON)")
    command.add_argument("--candidate", required=True, help="Root of the candidate framework copy")
    command = commands.add_parser("check", help="Check config and record schemas against a framework's supported schemas")
    command.add_argument("--candidate", help="Candidate framework root (default: installed framework)")
    commands.add_parser("current-pin", help="Print the pin to record on the first attempt of a new Work ID")
    command = commands.add_parser("pinned", help="Print the recorded or derived framework pin of a Work ID")
    command.add_argument("--work-id", required=True)
    command = commands.add_parser("show", help="Print a pinned framework file, verified against the pinned manifest")
    command.add_argument("--work-id", required=True)
    command.add_argument("--path", required=True, help="Repository-relative framework path")
    args = parser.parse_args(argv)
    root = Path(args.repository).resolve()
    try:
        if args.command == "plan":
            result = plan(root, Path(args.candidate).resolve())
            print(json.dumps(result, indent=2))
            return 0 if result["verdict"] != "BLOCKED" else 1
        if args.command == "check":
            source = Path(args.candidate).resolve() if args.candidate else root
            supported = (onboarding.read_json(source / onboarding.MANIFEST_PATH) or {}).get("compatibility", {}).get("supported_schemas", {})
            result = schema_compatibility(root, supported)
            print(json.dumps(result, indent=2))
            return 0 if result["compatible"] else 1
        if args.command == "current-pin":
            print(json.dumps(current_pin(root), indent=2))
        elif args.command == "pinned":
            print(json.dumps(pinned(root, args.work_id), indent=2))
        else:
            _, raw = show(root, args.work_id, args.path.replace("\\", "/"))
            sys.stdout.buffer.write(raw)
    except PinError as error:
        print(json.dumps({"error": str(error), "action": "stop for a Human recovery decision"}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
