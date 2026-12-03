"""Read-only shared evidence utility for SDLC records (docs/ai/contracts/SDLC_EVIDENCE_V1.md).

Discovers records in both persistence roots, validates the common evidence core, classifies
evidence currency (CURRENT / STALE / SUPERSEDED / UNVERIFIABLE), detects duplicate-finding
candidates and summarizes resume state. Every view is derived on demand; nothing is written.
Output is advisory: it is not semantic validation, approval, verification or a stage-start.
"""

import argparse
from datetime import datetime
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import sys


_SPEC = importlib.util.spec_from_file_location("governance_records", Path(__file__).resolve().parent / "governance_records.py")
records = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(records)

SCHEMA = "sdlc-evidence/1"
GOVERNANCE_SCHEMA = records.VERSION
CORE_SCHEMAS = {SCHEMA, GOVERNANCE_SCHEMA}
ROOTS = {"governance": "docs/sdlc-records/governance", "product": "docs/sdlc-records/product"}
RECORD_TYPES = {"attempt", "checkpoint", "evidence", "result", "gate-request", "gate-decision"}
RESULT_STATUSES = {"COMPLETED", "FAILED", "INTERRUPTED", "CANCELLED"}
DECISIONS = {"YES", "NO", "CONDITIONAL", "UNCLEAR"}
CURRENT, STALE, SUPERSEDED, UNVERIFIABLE = "CURRENT", "STALE", "SUPERSEDED", "UNVERIFIABLE"
SIMILARITY = 0.85
WORK_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CURRENCY_TYPES = {"evidence", "result"}
PROPOSAL_KIND = "framework-improvement-proposal"
TRIAGE_DECISIONS = {"ACCEPT", "DEFER", "REJECT"}
CONTEXT_VALUES = {"execution_profile": {"STANDARD", "STREAMLINED", "MINIMAL"},
                  "entry_type": {"NEW_PRODUCT", "CHANGE", "OPERATIONAL_INCIDENT", "RETIREMENT"},
                  "change_tier": {"T0", "T1", "T2"}}


def posix(path):
    return str(path).replace("\\", "/")


def relative_ok(path):
    pure = PurePosixPath(posix(path))
    return bool(pure.parts) and not pure.is_absolute() and ":" not in pure.parts[0] and ".." not in pure.parts


class Hashes:
    """Per-run file hash memo so each file is read at most once per command."""

    def __init__(self, root):
        self.root = root
        self.memo = {}

    def __call__(self, path):
        key = posix(path)
        if key not in self.memo:
            target = self.root / key
            self.memo[key] = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
        return self.memo[key]


def location(relative):
    """Classify a record file by its governed §30.1 location."""
    parts = PurePosixPath(relative).parts
    root_name = next((name for name, prefix in ROOTS.items() if relative.startswith(prefix + "/")), None)
    depth = len(PurePosixPath(ROOTS[root_name]).parts) if root_name else 0
    rest = parts[depth:]
    info = {"root": root_name, "work_id": rest[0] if rest else None, "container": None, "kind": "other"}
    name = parts[-1]
    if len(rest) >= 4 and rest[1] == "attempts":
        info["container"] = "/".join(parts[:depth + 3])
        if name == "attempt.json":
            info["kind"] = "attempt"
        elif re.fullmatch(r"checkpoint-\d+\.json", name):
            info["kind"] = "checkpoint"
        elif name == "result.json":
            info["kind"] = "result"
        elif name.startswith("evidence") and name.endswith(".json"):
            info["kind"] = "evidence"
    elif len(rest) >= 4 and rest[1] == "human-gates":
        info["container"] = "/".join(parts[:depth + 3])
        if len(rest) == 4 and name == "request.json":
            info["kind"] = "gate-request"
        elif len(rest) == 5 and rest[3] == "decisions" and name.endswith(".json"):
            info["kind"] = "gate-decision"
    return info


def field(data, payload, key):
    value = payload.get(key) if isinstance(payload, dict) else None
    return value if value is not None else data.get(key)


def context_errors(payload):
    """Validate the optional attempt context fields (framework pin, profile, entry type, change tier)."""
    errors = []
    pin = payload.get("framework")
    if pin is not None:
        if not (isinstance(pin, dict) and isinstance(pin.get("version"), str) and re.fullmatch(r"\d+\.\d+\.\d+", pin["version"])
                and isinstance(pin.get("manifest_sha256"), str) and re.fullmatch(r"[a-f0-9]{64}", pin["manifest_sha256"])
                and isinstance(pin.get("commit"), str) and re.fullmatch(r"[a-f0-9]{40}", pin["commit"])):
            errors.append("payload.framework must have version MAJOR.MINOR.PATCH, manifest_sha256 and a full 40-hex commit")
    for key, allowed in CONTEXT_VALUES.items():
        if key in payload and payload[key] not in allowed:
            errors.append(f"payload.{key} must be one of {sorted(allowed)}")
    return errors


def normalize(relative, raw):
    """Map a parsed record (sdlc-evidence/1, sdlc-governance/2 or historical) onto the common core view."""
    info = location(relative)
    entry = {"path": relative, **info, "schema": None, "core": False, "record_type": info["kind"], "identity": None,
             "process": None, "created": None, "status": None, "outcome": None, "next": None, "sequence": None,
             "boundary": None, "unfinished": None, "gate_type": None, "inputs": None, "refs": {}, "findings": [],
             "decision": None, "context": {}, "error": None}
    try:
        data = records.load(raw)
    except Exception as error:  # malformed records are reported, never repaired
        entry["error"] = f"Unparseable JSON: {error}"
        return entry
    if not isinstance(data, dict):
        entry["error"] = "Record is not a JSON object"
        return entry
    payload = data.get("payload") if isinstance(data.get("payload"), dict) else {}
    entry["schema"] = data.get("schema_version")
    entry["core"] = entry["schema"] in CORE_SCHEMAS
    entry["record_type"] = data.get("record_type") or info["kind"]
    entry["identity"] = data.get("record_identity")
    entry["process"] = field(data, payload, "process")
    entry["created"] = data.get("created_at_utc")
    for key, name in (("status", "status"), ("outcome", "outcome"), ("next", "next_permitted_action"),
                      ("sequence", "sequence"), ("boundary", "last_safe_boundary"),
                      ("unfinished", "unfinished_work"), ("gate_type", "gate_type")):
        entry[key] = field(data, payload, name)
    inputs = data.get("inputs") if entry["schema"] == SCHEMA else data.get("snapshot")
    if isinstance(inputs, list):
        entry["inputs"] = [item for item in inputs if isinstance(item, dict)]
    elif entry["core"] and data.get("inputs_reason"):
        entry["inputs"] = []
    if isinstance(data.get("records"), dict):
        entry["refs"] = {name: ref for name, ref in data["records"].items() if isinstance(ref, dict)}
    findings = payload.get("findings")
    if isinstance(findings, list):
        entry["findings"] = [item for item in findings if isinstance(item, dict)]
    entry["decision"] = field(data, payload, "decision")
    entry["context"] = {key: payload[key] for key in ("framework", "kind", "triage_decision", *CONTEXT_VALUES) if key in payload}
    return entry


def discover(root):
    root = Path(root)
    found, partials, reports, unrecognized = [], [], [], []
    for prefix in ROOTS.values():
        base = root / prefix
        if not base.is_dir():
            continue
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            relative = posix(path.relative_to(root))
            if path.name.endswith(".partial"):
                partials.append(relative)
            elif path.suffix == ".json":
                entry = normalize(relative, path.read_bytes())
                (found if entry["kind"] != "other" or entry["core"] else unrecognized).append(entry)
            elif path.suffix == ".md" and "/attempts/" in relative and "/attachments/" not in relative:
                reports.append(relative)
    return {"records": found, "partials": partials, "reports": reports, "unrecognized": [e["path"] for e in unrecognized]}


def superseded_paths(entries):
    return {posix(ref.get("path", "")) for entry in entries for name, ref in entry["refs"].items() if name == "supersedes"}


def currency(entry, hashes, superseded):
    if not entry["core"] or entry["inputs"] is None or entry["error"]:
        return UNVERIFIABLE, ["record lacks the common evidence core or recorded inputs"]
    if entry["path"] in superseded:
        return SUPERSEDED, []
    changed = []
    for item in entry["inputs"]:
        path = item.get("path")
        if not isinstance(path, str) or not relative_ok(path):
            return UNVERIFIABLE, [f"invalid input path {path!r}"]
        actual = hashes(path)
        expected = item.get("sha256") if item.get("present", True) else None
        if actual != expected:
            changed.append(posix(path))
    for name, ref in entry["refs"].items():
        path = ref.get("path")
        if name == "supersedes" or not isinstance(path, str) or not relative_ok(path):
            continue
        if hashes(path) != ref.get("sha256"):
            changed.append(f"{posix(path)} (records.{name})")
    return (STALE, changed) if changed else (CURRENT, [])


def finding_fingerprint(finding):
    subject = posix(finding.get("subject_path", "")).lower()
    category = str(finding.get("category", "")).upper()
    statement = re.sub(r"[^a-z0-9]+", " ", str(finding.get("statement", "")).lower()).strip()
    return hashlib.sha256(f"{subject}|{category}|{statement}".encode("utf-8")).hexdigest(), subject, category, statement


def duplicates(entries):
    flat = []
    for entry in entries:
        for finding in entry["findings"]:
            fingerprint, subject, category, statement = finding_fingerprint(finding)
            flat.append({"fingerprint": fingerprint, "subject": subject, "category": category, "statement": statement,
                         "finding_id": finding.get("finding_id"), "record": entry["path"], "work_id": entry["work_id"]})
    groups, seen = [], set()
    for index, first in enumerate(flat):
        if index in seen:
            continue
        exact = [i for i in range(index + 1, len(flat)) if flat[i]["fingerprint"] == first["fingerprint"]]
        if exact:
            seen.update(exact)
            groups.append({"kind": "EXACT", "fingerprint": first["fingerprint"], "findings": [flat[i] for i in [index] + exact]})
    for index, first in enumerate(flat):
        for other in flat[index + 1:]:
            if other["fingerprint"] == first["fingerprint"] or (other["subject"], other["category"]) != (first["subject"], first["category"]):
                continue
            if difflib.SequenceMatcher(None, first["statement"], other["statement"]).ratio() >= SIMILARITY:
                groups.append({"kind": "POSSIBLE", "fingerprint": None, "findings": [first, other]})
    for group in groups:
        for item in group["findings"]:
            item.pop("statement", None)
    return groups


def analyse(root):
    """Build the full derived view once: discovery, currency per evidence/result, duplicates."""
    root = Path(root)
    found = discover(root)
    hashes = Hashes(root)
    superseded = superseded_paths(found["records"])
    for entry in found["records"]:
        if entry["record_type"] in CURRENCY_TYPES or entry["kind"] in CURRENCY_TYPES:
            entry["currency"], entry["changed"] = currency(entry, hashes, superseded)
    found["duplicates"] = duplicates(found["records"])
    return found


def resume_view(view, work_id):
    entries = [e for e in view["records"] if e["work_id"] == work_id]
    partials = [p for p in view["partials"] if location(p)["work_id"] == work_id]
    attempts = {}
    for entry in entries:
        if entry["kind"] in {"attempt", "checkpoint", "result", "evidence"} and entry["container"]:
            attempts.setdefault(entry["container"], []).append(entry)
    attempt_rows = []
    for container, items in sorted(attempts.items()):
        start = next((e for e in items if e["kind"] == "attempt"), None)
        result = next((e for e in items if e["kind"] == "result"), None)
        checkpoints = sorted((e for e in items if e["kind"] == "checkpoint"), key=lambda e: e["path"])
        last = checkpoints[-1] if checkpoints else None
        process = (result or start or (last or {})).get("process") if (result or start or last) else None
        attempt_rows.append({
            "attempt": container, "process": process,
            "state": f"TERMINAL {result['status'] or '?'} / {result['outcome'] or '?'}" if result else "INCOMPLETE (liveness unknown)",
            "last_safe_boundary": None if result else (last or {}).get("boundary"),
            "unfinished_work": None if result else (last or {}).get("unfinished"),
            "result": result,
        })
    gates = {}
    for entry in entries:
        if entry["kind"] in {"gate-request", "gate-decision"}:
            gates.setdefault(entry["container"], []).append(entry)
    open_gates = []
    for container, items in sorted(gates.items()):
        request = next((e for e in items if e["kind"] == "gate-request"), None)
        if request and not any(e["kind"] == "gate-decision" for e in items):
            open_gates.append({"gate": container, "gate_type": request["gate_type"]})
    results = [row["result"] for row in attempt_rows if row["result"]]
    by_process = {}
    for result in results:
        if result.get("currency") != SUPERSEDED:
            by_process.setdefault(result["process"] or "?", []).append(result)
    stale = [e for e in entries if e.get("currency") == STALE]
    duplicate_groups = [g for g in view["duplicates"] if any(f["work_id"] == work_id for f in g["findings"])]
    actions = []
    if partials:
        actions.append(f"Reconcile leftover .partial files before publishing: {', '.join(partials)}")
    for row in attempt_rows:
        if row["result"] is None:
            actions.append(f"Reconcile incomplete attempt {row['attempt']} ({row['process'] or 'unknown process'}); "
                           f"last safe boundary: {row['last_safe_boundary'] or 'none recorded'}. Confirm it is not still running.")
    for process, items in sorted(by_process.items()):
        if len(items) > 1:
            actions.append(f"Reconcile {len(items)} competing non-superseded results for {process}; do not pick the newest.")
    for gate in open_gates:
        actions.append(f"Human decision pending on gate {gate['gate']} ({gate['gate_type'] or 'type not recorded'}).")
    for entry in stale:
        actions.append(f"Reassess {entry['process'] or entry['path']}: evidence is STALE ({', '.join(entry['changed'])}).")
    if not actions:
        current = [r for items in by_process.values() for r in items if r.get("currency") == CURRENT]
        if len(current) == 1 and current[0]["next"]:
            actions.append(f"Recorded next permitted action: {current[0]['next']} (reuse CURRENT evidence; validate preconditions).")
        elif current:
            actions.append("All results CURRENT; determine the next permitted process from the governed lifecycle.")
        elif entries:
            actions.append("No CURRENT result; establish evidence manually (records lack the evidence core).")
        else:
            actions.append("No records for this Work ID.")
    return {
        "work_id": work_id,
        "root": next((e["root"] for e in entries), location(partials[0])["root"] if partials else None),
        "attempts": [{k: v for k, v in row.items() if k != "result"} for row in attempt_rows],
        "open_gates": open_gates,
        "results": [{"process": r["process"], "path": r["path"], "status": r["status"], "outcome": r["outcome"],
                     "currency": r.get("currency"), "changed": r.get("changed", [])} for r in results],
        "partials": partials,
        "duplicates": duplicate_groups,
        "next_actions": actions,
    }


def status_view(view):
    work_ids = sorted({e["work_id"] for e in view["records"] if e["work_id"]} |
                      {location(p)["work_id"] for p in view["partials"]})
    rows = []
    for work_id in work_ids:
        resume = resume_view(view, work_id)
        counts = {}
        for result in resume["results"]:
            counts[result["currency"]] = counts.get(result["currency"], 0) + 1
        rows.append({"work_id": work_id, "root": resume["root"], "attempts": len(resume["attempts"]),
                     "incomplete": sum(1 for a in resume["attempts"] if a["state"].startswith("INCOMPLETE")),
                     "open_gates": len(resume["open_gates"]), "results": counts,
                     "duplicates": len(resume["duplicates"]), "next_action": resume["next_actions"][0]})
    return {"work_items": rows, "partials": len(view["partials"]), "unrecognized": view["unrecognized"]}


def validate(root, relative):
    """Structural check of one sdlc-evidence/1 record (draft or published). Returns a list of errors."""
    root = Path(root)
    relative = posix(relative)
    errors = []

    def need(condition, message):
        if not condition:
            errors.append(message)
        return condition

    if not need(relative_ok(relative) and (root / relative).is_file(), f"Record not found: {relative}"):
        return errors
    try:
        data = records.load((root / relative).read_bytes())
    except Exception as error:
        return [f"Unparseable JSON: {error}"]
    if not need(isinstance(data, dict), "Record is not a JSON object"):
        return errors
    if data.get("schema_version") == GOVERNANCE_SCHEMA:
        return ["sdlc-governance/2 record: validate with scripts/governance_records.py (stricter contract)"]
    need(data.get("schema_version") == SCHEMA, f"schema_version must be {SCHEMA}")
    record_type = data.get("record_type")
    need(record_type in RECORD_TYPES, f"record_type must be one of {sorted(RECORD_TYPES)}")
    need(isinstance(data.get("record_identity"), str) and data["record_identity"].strip(), "record_identity required")
    need(isinstance(data.get("process"), str) and data["process"].strip(), "process required")
    work_id = data.get("work_id")
    if need(isinstance(work_id, str) and WORK_ID.fullmatch(work_id), "work_id must be lowercase kebab-case"):
        where = location(relative.removesuffix(".partial"))
        need(where["root"] is None or where["work_id"] == work_id, "work_id does not match the record's Work ID directory")
        if where["kind"] != "other" and record_type in RECORD_TYPES:
            need(where["kind"] == record_type, f"record_type {record_type} does not match file location ({where['kind']})")
    try:
        datetime.strptime(str(data.get("created_at_utc")), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        try:
            datetime.strptime(str(data.get("created_at_utc")), "%Y-%m-%dT%H:%M:%S.%fZ")
        except ValueError:
            errors.append("created_at_utc must be UTC ISO 8601 ending in Z")
    payload = data.get("payload")
    if not need(isinstance(payload, dict), "payload object required"):
        payload = {}
    inputs = data.get("inputs")
    if need(isinstance(inputs, list), "inputs list required"):
        if record_type in CURRENCY_TYPES and not inputs:
            need(isinstance(data.get("inputs_reason"), str) and data["inputs_reason"].strip(), "inputs empty without inputs_reason")
        for item in inputs:
            if not need(isinstance(item, dict) and isinstance(item.get("path"), str) and relative_ok(item["path"]),
                        f"invalid input entry {item!r}"):
                continue
            if need(isinstance(item.get("present"), bool), f"input {item['path']}: present boolean required") and item["present"]:
                need(isinstance(item.get("sha256"), str) and re.fullmatch(r"[a-f0-9]{64}", item["sha256"]),
                     f"input {item['path']}: sha256 required")
    refs = data.get("records")
    hashes = Hashes(root)
    if need(isinstance(refs, dict), "records map required"):
        view = None
        for name, ref in refs.items():
            if not need(isinstance(ref, dict) and all(isinstance(ref.get(k), str) for k in ("work_id", "path", "identity", "sha256")),
                        f"records.{name}: work_id, path, identity and sha256 required"):
                continue
            if not need(relative_ok(ref["path"]), f"records.{name}: invalid path"):
                continue
            if not need(hashes(ref["path"]) == ref["sha256"], f"records.{name}: missing or SHA-256 mismatch ({ref['path']})"):
                continue
            if name.startswith("inherited_"):
                view = view or analyse(root)
                target = next((e for e in view["records"] if e["path"] == posix(ref["path"])), None)
                state = target.get("currency") if target else None
                need(state == CURRENT, f"records.{name}: inherited evidence must be CURRENT (is {state or 'not an evidence/result record'})")
        if "supersedes" in refs:
            need(isinstance(payload.get("supersession_reason"), str) and payload["supersession_reason"].strip(),
                 "payload.supersession_reason required with records.supersedes")
    if record_type == "attempt":
        need(data.get("attempt_id") == data.get("record_identity"), "attempt_id must equal record_identity")
        need(isinstance(payload.get("stage_start"), dict), "payload.stage_start required")
        errors.extend(context_errors(payload))
    if record_type == "evidence" and payload.get("kind") == PROPOSAL_KIND:
        for key in ("summary", "problem", "proposal", "source"):
            need(isinstance(payload.get(key), str) and payload[key].strip(), f"payload.{key} required for {PROPOSAL_KIND}")
        paths = payload.get("affected_paths")
        need(isinstance(paths, list) and paths and all(isinstance(p, str) and relative_ok(p) for p in paths),
             "payload.affected_paths must be a non-empty list of repository-relative paths")
    if record_type in {"checkpoint", "evidence", "result"}:
        need(isinstance(data.get("attempt_id"), str) and data["attempt_id"].strip(), "attempt_id required")
    if record_type == "checkpoint":
        need(isinstance(payload.get("sequence"), str) and payload["sequence"].isdigit(), "payload.sequence zero-padded digits required")
        for key in ("last_safe_boundary", "unfinished_work", "continuation_prerequisites"):
            need(key in payload, f"payload.{key} required")
    if record_type == "result":
        need(payload.get("status") in RESULT_STATUSES, f"payload.status must be one of {sorted(RESULT_STATUSES)}")
        need(isinstance(payload.get("outcome"), str) and payload["outcome"].strip(), "payload.outcome required")
        need(isinstance(payload.get("unresolved"), list), "payload.unresolved list required")
        need(isinstance(payload.get("next_permitted_action"), str), "payload.next_permitted_action required")
        need(isinstance(refs, dict) and "report" in refs, "records.report required")
    if record_type in {"gate-request", "gate-decision"}:
        for key in ("gate_id", "gate_type", "exact_subject"):
            need(isinstance(payload.get(key), str) and payload[key].strip(), f"payload.{key} required")
    if record_type == "gate-decision":
        need(payload.get("decision") in DECISIONS, f"payload.decision must be one of {sorted(DECISIONS)}")
        for key in ("verbatim_response", "attributable_source"):
            need(isinstance(payload.get(key), str) and payload[key].strip(), f"payload.{key} required")
        need(isinstance(refs, dict) and "request" in refs, "records.request required")
        if "triage_decision" in payload:
            need(payload["triage_decision"] in TRIAGE_DECISIONS, f"payload.triage_decision must be one of {sorted(TRIAGE_DECISIONS)}")
    findings = payload.get("findings", [])
    if need(isinstance(findings, list), "payload.findings must be a list"):
        for finding in findings:
            need(isinstance(finding, dict) and all(isinstance(finding.get(k), str) and finding[k].strip()
                                                   for k in ("finding_id", "subject_path", "category", "severity", "statement")),
                 f"finding entry requires finding_id, subject_path, category, severity, statement: {finding!r}")
    return errors


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |" for row in rows]
    return "\n".join(lines)


def render_status(status):
    out = ["# SDLC Evidence Status", "", "> Derived view regenerated on demand; advisory only.", ""]
    if not status["work_items"]:
        out.append("No Work IDs found under the persistence roots.")
    else:
        out.append(table(["Work ID", "Root", "Attempts", "Incomplete", "Open gates", "Results", "Duplicates", "Next action"],
                         [[r["work_id"], r["root"], r["attempts"], r["incomplete"], r["open_gates"],
                           ", ".join(f"{k}:{v}" for k, v in sorted(r["results"].items())) or "-", r["duplicates"], r["next_action"]]
                          for r in status["work_items"]]))
    if status["unrecognized"]:
        out += ["", "Unrecognized JSON files: " + ", ".join(status["unrecognized"])]
    return "\n".join(out)


def render_resume(resume):
    out = [f"# Resume: `{resume['work_id']}`", "", "> Advisory. Validate records, authority and preconditions; obtain any required stage-start.", "",
           "## Next actions", ""] + [f"{i}. {a}" for i, a in enumerate(resume["next_actions"], 1)]
    out += ["", "## Attempts", "", table(["Attempt", "Process", "State", "Last safe boundary"],
                                         [[a["attempt"], a["process"], a["state"], a["last_safe_boundary"] or "-"] for a in resume["attempts"]])
            if resume["attempts"] else "None."]
    out += ["", "## Results and evidence currency", "", table(["Process", "Outcome", "Currency", "Changed inputs", "Path"],
                                                              [[r["process"], r["outcome"], r["currency"], ", ".join(r["changed"]) or "-", r["path"]] for r in resume["results"]])
            if resume["results"] else "None."]
    out += ["", "## Open human gates", ""] + ([f"- {g['gate']} ({g['gate_type']})" for g in resume["open_gates"]] or ["None."])
    out += ["", "## Duplicate-finding candidates", ""] + ([f"- {g['kind']}: " + "; ".join(f"{f['finding_id']} in {f['record']}" for f in g["findings"])
                                                           for g in resume["duplicates"]] or ["None."])
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repository", default=".")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    commands = parser.add_subparsers(dest="command", required=True)
    validate_parser = commands.add_parser("validate", help="structurally validate one sdlc-evidence/1 record")
    validate_parser.add_argument("record")
    commands.add_parser("discover", help="list records, reports, partial and unrecognized files")
    commands.add_parser("status", help="summarize every Work ID")
    resume_parser = commands.add_parser("resume", help="resume view for one Work ID")
    resume_parser.add_argument("--work-id", required=True)
    commands.add_parser("stale", help="list evidence/result currency")
    commands.add_parser("duplicates", help="list duplicate-finding candidates")
    args = parser.parse_args(argv)
    root = Path(args.repository).resolve()

    if args.command == "validate":
        errors = validate(root, args.record)
        print(json.dumps({"record": posix(args.record), "valid": not errors, "errors": errors}, indent=2))
        return 0 if not errors else 2
    view = analyse(root)
    if args.command == "discover":
        result = {k: view[k] for k in ("partials", "reports", "unrecognized")}
        result["records"] = [{k: e[k] for k in ("path", "root", "work_id", "kind", "schema", "process", "identity")} for e in view["records"]]
        print(json.dumps(result, indent=2))
    elif args.command == "status":
        status = status_view(view)
        print(json.dumps(status, indent=2) if args.json else render_status(status))
    elif args.command == "resume":
        resume = resume_view(view, args.work_id)
        print(json.dumps(resume, indent=2) if args.json else render_resume(resume))
    elif args.command == "stale":
        rows = [{"path": e["path"], "process": e["process"], "currency": e["currency"], "changed": e["changed"]}
                for e in view["records"] if "currency" in e]
        print(json.dumps(rows, indent=2) if args.json else
              (table(["Currency", "Process", "Changed", "Path"], [[r["currency"], r["process"], ", ".join(r["changed"]) or "-", r["path"]] for r in rows]) if rows else "No evidence or result records."))
    elif args.command == "duplicates":
        print(json.dumps(view["duplicates"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
