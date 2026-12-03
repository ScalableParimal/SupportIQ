"""Install a verified repository-local framework copy from a separate source checkout.

Plan is read-only. Apply requires the SHA-256 of the exact reviewed plan, including any
new project configuration. This is installation permission, never adoption or an Audit.
Existing different files and framework upgrades are refused; no Git state is changed.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys


SPEC = importlib.util.spec_from_file_location("sdlc_onboarding", Path(__file__).resolve().parent / "sdlc_onboarding.py")
onboarding = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(onboarding)


class InstallError(Exception):
    pass


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_path(root, relative):
    path = PurePosixPath(relative)
    parts = relative.split("/")
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
    if (not relative or path.is_absolute() or str(path) != relative
            or any(p in ("", ".", "..") or p.rstrip(" .") != p
                   or re.search(r'[\\:<>"|?*\x00-\x1f]', p)
                   or p.split(".")[0].upper() in reserved for p in parts)):
        raise InstallError(f"unsafe repository-relative path: {relative!r}")
    current = root
    for part in ("", *parts):
        if part:
            if current.exists() and not current.is_dir():
                raise InstallError(f"parent path is not a directory: {current}")
            current = current / part
        if current.exists() or current.is_symlink():
            info = current.lstat()
            if current.is_symlink() or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise InstallError(f"symlink/junction/reparse path is not allowed: {current}")
    if not current.resolve().is_relative_to(root):
        raise InstallError(f"path escapes repository: {relative}")
    return current


def repository(value):
    raw = Path(value).absolute()
    # Check ancestors before resolving so a junction cannot silently select a different root.
    for path in (raw, *raw.parents):
        if path.exists() or path.is_symlink():
            info = path.lstat()
            if path.is_symlink() or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise InstallError(f"repository is behind a symlink/junction: {raw}")
    root = raw.resolve()
    top = onboarding.git(root, "rev-parse", "--show-toplevel")
    if not top or Path(top).resolve() != root:
        raise InstallError(f"select the Git repository root, not a subdirectory: {root}")
    identity = onboarding.repository_id(onboarding.git(root, "remote", "get-url", "origin"))
    if not identity or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", identity):
        raise InstallError(f"repository needs a canonical GitHub origin: {root}")
    return root, identity


def source_files(root):
    manifest_path = safe_path(root, onboarding.MANIFEST_PATH)
    if not manifest_path.is_file():
        raise InstallError("source framework manifest is missing")
    raw = manifest_path.read_bytes()
    try:
        manifest = json.loads(raw)
    except ValueError as error:
        raise InstallError(f"source manifest is invalid JSON: {error}") from error
    if (not isinstance(manifest, dict) or manifest.get("schema") != onboarding.MANIFEST_SCHEMA
            or not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("framework_version", "")))
            or not isinstance(manifest.get("files"), list) or not manifest["files"]):
        raise InstallError("source manifest needs a supported schema, version and non-empty files list")
    files, names = {}, set()
    for item in manifest["files"]:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            raise InstallError("manifest file entry needs a path and SHA-256")
        name, expected = item["path"], item.get("sha256")
        target = safe_path(root, name)
        if name.casefold() in names or not onboarding.framework_files([name]):
            raise InstallError(f"duplicate or non-framework manifest path: {name}")
        names.add(name.casefold())
        if not re.fullmatch(r"[0-9a-f]{64}", str(expected or "")):
            raise InstallError(f"invalid SHA-256 for {name}")
        if not target.is_file() or digest(target.read_bytes()) != expected:
            raise InstallError(f"source file missing or changed: {name}")
        files[name] = expected
    required = {*onboarding.MASTERS, onboarding.CHANGELOG_PATH,
                ".github/agents/repository-onboarding.agent.md", ".github/skills/repository-onboarding/SKILL.md",
                "scripts/sdlc_onboarding.py", "scripts/governance_records.py"}
    if required - files.keys():
        raise InstallError(f"source manifest lacks required onboarding files: {sorted(required - files.keys())}")
    unlisted = set(onboarding.framework_files(onboarding.listed_files(root), root)) - files.keys()
    if unlisted:
        raise InstallError(f"source framework files are unlisted: {sorted(unlisted)}")
    files[onboarding.MANIFEST_PATH] = digest(raw)
    return manifest, dict(sorted(files.items()))


def plan(source, target):
    source, source_id = repository(source)
    target, target_id = repository(target)
    if source == target or source.is_relative_to(target) or target.is_relative_to(source):
        raise InstallError("source and product must be separate, non-nested repositories")
    manifest, files = source_files(source)
    existing_manifest = safe_path(target, onboarding.MANIFEST_PATH)
    if existing_manifest.exists() and (not existing_manifest.is_file()
                                      or onboarding.sha256(existing_manifest) != files[onboarding.MANIFEST_PATH]):
        raise InstallError("another framework revision is installed; use sdlc_upgrade.py plan and the separate upgrade route")
    actions = []
    for name, expected in files.items():
        path = safe_path(target, name)
        if path.exists() and (not path.is_file() or onboarding.sha256(path) != expected):
            raise InstallError(f"installation conflict; existing file will not be overwritten: {name}")
        actions.append({"path": name, "sha256": expected, "action": "KEEP" if path.exists() else "CREATE"})
    config_path = safe_path(target, onboarding.CONFIG_PATH)
    if config_path.exists():
        config = onboarding.config_status(target, target_id)
        if not config["valid"] or not config["matches_origin"]:
            raise InstallError(f"existing configuration is invalid or belongs to another repository: {config.get('error')}")
        config_bytes = None
        config_sha = onboarding.sha256(config_path)
    else:
        proposal = onboarding.propose_config(target)
        # Installation does not record an adopted framework pin.
        proposal.pop("framework", None)
        config_bytes = encoded(proposal).decode("utf-8")
        config_sha = digest(config_bytes.encode("utf-8"))
    receipt_path = safe_path(target, onboarding.INSTALLATION_PATH)
    preserved = sorted(set(onboarding.framework_files(onboarding.listed_files(target))) - files.keys())
    if receipt_path.exists():
        receipt = onboarding.installation_metadata(target)
        if receipt["manifest_sha256"] != files[onboarding.MANIFEST_PATH] or receipt["product_repository"] != target_id:
            raise InstallError("installation metadata belongs to another framework or product")
        if set(receipt["preserved_paths"]) & files.keys():
            raise InstallError("installation metadata cannot exempt a manifest-listed file")
    else:
        for name in preserved:
            safe_path(target, name)
        receipt = {
            "schema": onboarding.INSTALLATION_SCHEMA, "mode": "repository-local-copy",
            "product_repository": target_id, "source_repository": source_id,
            "source_commit": onboarding.git(source, "rev-parse", "HEAD"),
            "manifest_sha256": files[onboarding.MANIFEST_PATH], "preserved_paths": preserved,
        }
    return {
        "notice": "Installation only; not bootstrap, audit, adoption, stage-start, commit or upgrade approval.",
        "source": {"root": str(source), "repository": source_id, "head": onboarding.git(source, "rev-parse", "HEAD")},
        "target": {"root": str(target), "repository": target_id, "head": onboarding.git(target, "rev-parse", "HEAD")},
        "version": manifest["framework_version"], "files": actions,
        "configuration": {"path": onboarding.CONFIG_PATH, "action": "CREATE" if config_bytes is not None else "KEEP",
                          "sha256": config_sha, "exact_utf8": config_bytes},
        "installation": {"path": onboarding.INSTALLATION_PATH, "action": "KEEP" if receipt_path.exists() else "CREATE",
                         "sha256": onboarding.sha256(receipt_path) if receipt_path.exists() else digest(encoded(receipt)),
                         "content": receipt},
    }


def reviewed_plan(source, target):
    result = plan(source, target)
    return {**result, "approval_sha256": digest(encoded(result))}


def apply(source, target, approval):
    reviewed = reviewed_plan(source, target)
    if approval != reviewed["approval_sha256"]:
        raise InstallError("approval does not match the current plan; review a fresh plan before writing")
    source, target = Path(reviewed["source"]["root"]), Path(reviewed["target"]["root"])
    pending = {}
    # Read and verify every approved source before any target writes.
    for item in reviewed["files"]:
        raw = safe_path(source, item["path"]).read_bytes()
        if digest(raw) != item["sha256"]:
            raise InstallError(f"source changed after preflight: {item['path']}")
        if item["action"] == "CREATE":
            pending[item["path"]] = raw
    config = reviewed["configuration"]
    if config["action"] == "CREATE":
        pending[config["path"]] = config["exact_utf8"].encode("utf-8")
    installation = reviewed["installation"]
    if installation["action"] == "CREATE":
        pending[installation["path"]] = encoded(installation["content"])
    written = []
    try:
        for name, raw in pending.items():
            path = safe_path(target, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            safe_path(target, name)
            with path.open("xb") as output:
                output.write(raw)
            written.append(name)
            if path.read_bytes() != raw:
                raise InstallError(f"readback mismatch: {name}")
        for item in [*reviewed["files"], config, installation]:
            if onboarding.sha256(safe_path(target, item["path"])) != item["sha256"]:
                raise InstallError(f"post-installation mismatch: {item['path']}")
        check = onboarding.manifest_check(target, onboarding.listed_files(target))
        if not check["valid"]:
            raise InstallError(f"post-installation manifest check failed: {check}")
    except (OSError, InstallError) as error:
        raise InstallError(f"installation incomplete: {error}; files created so far: {written}. "
                           "No existing files were overwritten. Inspect and re-plan before retry.") from error
    return {"status": "INSTALLED - ONBOARDING PENDING", "version": reviewed["version"], "created": written,
            "next_action": "Open the product repository in VS Code; refresh customizations if needed, "
                           "select Repository Onboarding and ask 'Onboard this repository'. "
                           "Installation does not satisfy G3-G10."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(Path(__file__).resolve().parents[1]), help="Framework Git checkout")
    parser.add_argument("--repository", default=".", help="Product Git repository root")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("plan", help="Print exact installation/configuration plan and approval SHA-256")
    command = commands.add_parser("apply", help="Install only the exact Human-approved plan")
    command.add_argument("--approve-plan", required=True, help="SHA-256 of the reviewed plan")
    args = parser.parse_args(argv)
    try:
        result = (reviewed_plan(args.source, args.repository) if args.command == "plan"
                  else apply(args.source, args.repository, args.approve_plan))
        print(json.dumps(result, indent=2))
        return 0
    except (InstallError, onboarding.ReleaseError, OSError, ValueError) as error:
        print(json.dumps({"status": "BLOCKED", "error": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
