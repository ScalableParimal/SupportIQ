"""Proposed governance JSON record checker/publisher; not an authority broker."""

import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import subprocess
import sys
import uuid
from datetime import datetime


VERSION = "sdlc-governance/2"
CONFIG_PATH = r"docs\ai\config\sdlc-project.json"
CONFIG_VERSION = 1
PREFIX = r"docs\sdlc-records\governance"
PRODUCT_PREFIX = r"docs\sdlc-records\product"
AUDIT = "Governance Audit"
REMEDIATION = "Governance Remediation"
INVESTIGATION = "Finding Investigation"
DECISION = "Corrective Change Decision & Plan Update"
APPLICATION = "Governance Amendment Application"
VERIFICATION = "Independent Governance Verification"
REVIEW = "Independent Governance Review"
PROCESSES = {AUDIT, REMEDIATION, INVESTIGATION, DECISION, APPLICATION, VERIFICATION, REVIEW}
GROUPS = {
    "Governance Audit", "Governance Remediation", "SDLC Process Orchestration",
    "SDLC Portability Assessment", "Project Instructions Setup",
    "Governance Amendment Application", "Independent Governance Verification",
    "Independent Governance Review", "Repository Baseline Setup", "Optional UI Prototyping",
    "Repository Onboarding", "Architecture and Security Design", "Release and Deployment",
    "Production Operations",
}
COUNTS = {
    "critical", "high", "medium", "low", "ambiguities",
    "missing_governance_controls", "unsupported_governance_controls", "broken_references",
}
DISCLOSURE = (
    "If Independent Governance Verification or Review uses procedural non-mutation assurance, "
    "matching endpoint fingerprints cannot prove the absence of transient writes or same-principal tampering. "
    "This assurance is procedural; it does not establish enforced read-only access, equivalent prevention, "
    "or guaranteed security. This statement is disclosure, not a separate risk-acceptance gate."
)
ENHANCEMENT = "HUMAN-REQUESTED GOVERNANCE ENHANCEMENT (NON-FINDING)"
FINDING_OUTCOMES = {
    "FINDING CONFIRMED", "FINDING REJECTED", "TEST DEFECT",
    "REQUIREMENT OR PLAN CLARIFICATION REQUIRED", "EVIDENCE REQUIRED",
    "CORRECTIVE DIRECTION IDENTIFIED",
}
DECISION_OUTCOMES = {
    "FINDING REJECTED", "FINDING ACCEPTED \u2014 NO PLAN CHANGE REQUIRED",
    "FINDING ACCEPTED \u2014 PLAN CHANGE REQUIRED",
    "FINDING ACCEPTED \u2014 OTHER GOVERNED ARTIFACT CHANGE REQUIRED",
    "REQUIREMENT CLARIFICATION REQUIRED", "ADDITIONAL EVIDENCE REQUIRED",
}
ENHANCEMENT_DECISIONS = {
    "HUMAN-REQUESTED ENHANCEMENT \u2014 PROPOSAL REQUIRED",
    "HUMAN-REQUESTED ENHANCEMENT \u2014 NO CHANGE RECOMMENDED",
    "HUMAN-REQUESTED ENHANCEMENT \u2014 NOT ADMITTED", "ADDITIONAL EVIDENCE REQUIRED",
}
OUTCOMES = {
    AUDIT: {"CONSISTENT", "CONSISTENT WITH MINOR FINDINGS", "INCONSISTENT", "CANNOT COMPLETE AUDIT"},
    REMEDIATION: {"COMPLETE", "CONTINUING", "PAUSED", "BLOCKED"},
    APPLICATION: {"APPLIED", "PARTIAL FAILURE", "CANNOT COMPLETE"},
    VERIFICATION: {"PASS", "FINDINGS", "CANNOT COMPLETE"},
    REVIEW: {"PASS", "FINDINGS", "CANNOT COMPLETE"},
}
SUCCESS = {"CONSISTENT", "COMPLETE", "APPLIED", "PASS", "HUMAN-REQUESTED ENHANCEMENT CONTEXT ESTABLISHED"}
COMMON_RULES = {2, 3, 6, 7, 8, 43, 44, 45, 46, 47, 50}
STAGE_RULES = {
    AUDIT: {1, 9, 10, 11, 34, 35, 36, 37, 42, 49},
    REMEDIATION: {12, 13, 38, 39, 40, 41, 42, 48},
    INVESTIGATION: {4, 5, 14, 15, 16},
    DECISION: {17, 18, 19, 20, 21, 22, 23, 33},
    APPLICATION: {20, 21, 22, 23, 24, 25, 26, 40},
    VERIFICATION: {20, 21, 22, 27, 28, 31, 32, 33},
    REVIEW: {20, 21, 22, 29, 30, 31, 32, 33},
}


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def text(value, label):
    require(isinstance(value, str) and bool(value.strip()), label + ": nonempty text required")
    require(value not in {"NOT ASSIGNED", "TODO", "[PLACEHOLDER]"}, label + ": placeholder")
    return value


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value), "Invalid SHA-256")
    return value


def invocation_id(value):
    require(isinstance(value, str) and re.fullmatch(r"\d{8}T\d{6}Z-[a-f0-9-]{36}", value), "Timestamp-plus-UUID identity required")
    moment, identifier = value.split("Z-", 1)
    datetime.strptime(moment, "%Y%m%dT%H%M%S")
    parsed = uuid.UUID(identifier)
    require(parsed.version == 4 and str(parsed) == identifier, "Canonical UUIDv4 required")


def project_config(root):
    """Load the product-owned project configuration that keeps product identity out of framework files."""
    path = Path(root) / PureWindowsPath(CONFIG_PATH)
    try:
        config = load(path.read_bytes())
    except FileNotFoundError:
        raise Invalid("Missing project configuration: " + CONFIG_PATH) from None
    return check_config(config)


def check_config(config):
    """Validate a parsed project configuration object and return it."""
    require(isinstance(config, dict) and config.get("config_version") == CONFIG_VERSION, "Unsupported project configuration version")
    project = config.get("project")
    require(isinstance(project, dict), "Project configuration requires a project object")
    for key in ("name", "repository", "local_state_namespace"):
        text(project.get(key), "project." + key)
        require("<" not in project[key], "project." + key + ": template placeholder")
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", project["repository"]), "project.repository must be owner/name")
    require(re.fullmatch(r"[A-Za-z0-9_.-]+", project["local_state_namespace"]), "project.local_state_namespace must be a single path segment")
    environments = config.get("environments", [])
    require(isinstance(environments, list), "environments must be a list in promotion order")
    names = set()
    for index, environment in enumerate(environments):
        label = "environments[" + str(index) + "]"
        require(isinstance(environment, dict), label + " must be an object")
        text(environment.get("name"), label + ".name")
        require(environment["name"] not in names, label + ".name is duplicated")
        names.add(environment["name"])
        require(environment.get("kind") in ("production", "non-production"), label + ".kind must be production or non-production")
    if "framework" in config:
        pin = config["framework"]
        require(isinstance(pin, dict), "framework must be an object")
        require(isinstance(pin.get("version"), str) and re.fullmatch(r"\d+\.\d+\.\d+", pin["version"]), "framework.version must be MAJOR.MINOR.PATCH")
        require(isinstance(pin.get("manifest_sha256"), str) and re.fullmatch(r"[0-9a-f]{64}", pin["manifest_sha256"]), "framework.manifest_sha256 must be a lowercase SHA-256")
    return config


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON property: " + key)
        result[key] = value
    return result


def load(data):
    return json.loads(
        data.decode("utf-8-sig"), object_pairs_hook=unique_pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(Invalid("Non-finite JSON: " + value)),
    )


def safe_path(root, relative):
    require(isinstance(relative, str) and "/" not in relative, "Canonical Windows relative path required")
    path = PureWindowsPath(relative)
    require(relative == str(path) and not path.drive and not path.root, "Noncanonical or absolute path")
    require(path.parts and all(part not in {".", ".."} for part in path.parts), "Path traversal")
    for part in path.parts:
        require(not re.search(r'[<>:"|?*\x00-\x1f]', part), "Invalid path character")
        require(not part.endswith((" ", ".")), "Invalid path suffix")
        require(not re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part), "Reserved path")
    current = root
    for part in path.parts:
        current = current / part
        if current.exists() or current.is_symlink():
            attributes = current.lstat().st_file_attributes
            require(not attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT, "Reparse-point path rejected")
    require(len(str(current)) < 260, "Path exceeds initial supported limit")
    return current


def reference(root, ref):
    require(isinstance(ref, dict), "Integrity-bound reference required")
    data = safe_path(root, ref["path"]).read_bytes()
    require(digest(data) == sha(ref["sha256"]), "Reference content changed: " + ref["path"])
    identity = text(ref["identity"], "Reference identity")
    if ref["path"].endswith(".json"):
        record = load(data)
        require(record["record_identity"] == identity, "Reference identity mismatch")
        return record
    require(identity in data.decode("utf-8-sig"), "Report identity not found in bound bytes")
    return None


def graph(root, refs, stack=(), done=None):
    if done is None:
        done = set()
    for ref in refs.values():
        path = ref["path"]
        require(path not in stack, "Circular record reference")
        linked = reference(root, ref)
        if path in done:
            continue
        if linked is not None and linked.get("schema_version") == VERSION:
            require(linked["work_id"] == ref["work_id"], "Reference Work ID mismatch")
            graph(root, linked["records"], stack + (path,), done)
        done.add(path)


def predecessor(root, record, name, process, outcomes=None):
    ref = record["records"][name]
    require(ref["work_id"] == record["work_id"], "Cross-work predecessor")
    previous = reference(root, ref)
    require(previous is not None and previous["process"] == process, "Wrong predecessor process: " + name)
    require(previous["record_type"] == "result" or previous["record_type"].endswith("-result"), "Predecessor is not a result")
    require(previous["work_id"] == record["work_id"], "Wrong predecessor Work ID")
    require(previous.get("status") == "COMPLETED", "Incomplete predecessor: " + name)
    if outcomes is not None:
        require(previous["outcome"] in outcomes, "Unsuccessful predecessor: " + name)
    return previous


def same_chain(previous, current, names):
    if previous.get("schema_version") == VERSION:
        for name in names:
            require(previous["records"][name] == current["records"][name], "Native predecessor chain mismatch: " + name)


def target_set(root, targets, expected_field):
    require(isinstance(targets, list) and targets, "Explicit target set required")
    seen = set()
    for item in targets:
        path = item["path"]
        require(path.casefold() not in seen, "Duplicate target path")
        seen.add(path.casefold())
        actual = safe_path(root, path)
        expected = item[expected_field]
        if expected is None:
            require(not actual.exists(), "Expected target absence: " + path)
        else:
            require(digest(actual.read_bytes()) == sha(expected), "Target mismatch: " + path)


def audit_clean(record):
    payload = record["payload"]
    require(payload["core"] == {"expected": 52, "found": 52, "assessed": 52}, "Incomplete 52-core coverage")
    require(set(payload["counts"]) == COUNTS, "Missing or unexpected Audit counters")
    require(all(type(value) is int and value >= 0 for value in payload["counts"].values()), "Invalid Audit count")
    require(set(payload["groups"]) == GROUPS, "Incomplete mechanism-group set")
    for group in payload["groups"].values():
        require(group["result"] == "PASS", "Unresolved mechanism")
        require(all(type(group[key]) is int and group[key] > 0 for key in ("expected", "present", "assessed")), "Invalid group coverage")
        require(group["expected"] == group["present"] == group["assessed"], "Incomplete group coverage")
        require(bool(group["source_evidence"]), "Group source/evidence references required")
    require(all(value == 0 for value in payload["counts"].values()), "Nonzero Audit count")


def actors(root, record):
    bindings = record["payload"]["actors"]
    require(set(bindings) == {"preparer", "applier", "verifier", "reviewer"}, "Four actor bindings required")
    paths = []
    for binding in bindings.values():
        path = binding["path"]
        require(digest(safe_path(root, path).read_bytes()) == sha(binding["sha256"]), "Actor definition changed")
        paths.append(path.casefold())
    require(len(set(paths)) == 4, "Actor identities must be distinct")
    require(bindings["applier"]["path"].casefold() not in {
        r".github\agents\sdlc-process-orchestrator.agent.md",
        r".github\agents\sdlc-governance-remediation.agent.md",
    }, "Initial applier must use the separately designated application role")
    return bindings


def checked_tree(root, base):
    for entry in base.iterdir():
        safe_path(root, str(entry.relative_to(root)))
        yield entry
        if entry.is_dir():
            yield from checked_tree(root, entry)


def new_work(root, record, draft_scope):
    work_id = record["work_id"]
    if record["subject_type"] == ENHANCEMENT:
        require(work_id.startswith("gov-enhancement-"), "New enhancement ID prefix")
        identifier = uuid.UUID(work_id.removeprefix("gov-enhancement-"))
        require(identifier.version == 4 and str(identifier) == work_id.removeprefix("gov-enhancement-"), "UUIDv4 required")
    own = safe_path(root, draft_scope)
    for prefix in (PREFIX, PRODUCT_PREFIX):
        base = safe_path(root, prefix)
        if not base.exists():
            continue
        entries = list(checked_tree(root, base))
        for directory in (entry for entry in entries if work_id in entry.name):
            require(directory == own.parent.parent, "Work ID directory collision")
            for entry in (child for child in entries if child != directory and child.is_relative_to(directory)):
                require(entry == own or entry in own.parents or entry.parent == own, "Competing Work ID scope")
                if entry.is_file():
                    require(entry.name.endswith(".partial"), "Work ID already reserved")
        for path in (entry for entry in entries if entry.is_file() and entry.suffix == ".json"):
            raw = path.read_bytes()
            if work_id.encode("utf-8") in raw:
                existing = load(raw)
                require(existing.get("work_id") != work_id and existing.get("feature", {}).get("id") != work_id, "Work ID metadata collision")


def check_stage(root, record, admitting):
    process, payload = record["process"], record["payload"]
    route = payload["route"]
    routes = {
        AUDIT: {"bootstrap", "standalone", "inherited", "post-amendment"},
        REMEDIATION: {"finding-cycle"},
        INVESTIGATION: {"finding", "enhancement"},
        DECISION: {"finding", "enhancement"},
        APPLICATION: {"amendment"},
        VERIFICATION: {"amendment"},
        REVIEW: {"amendment"},
    }
    require(route in routes[process], "Invalid process route")
    if "framework_change_route" in payload:
        require(process == AUDIT and payload["framework_change_route"] == "DIRECT_EDIT", "Direct-edit marker is for Governance Audit only")
        require(route in {"bootstrap", "standalone"}, "Direct-edit Audit cannot use governed amendment predecessors")
        request = payload["direct_edit_request"]
        require(isinstance(request, dict), "Direct-edit request and scope required")
        for key in ("source", "scope"):
            text(request[key], "Direct-edit request " + key)
        editor = payload["direct_editor"]
        require(editor["path"].casefold() != record["creator"]["definition"]["path"].casefold(), "Direct editor cannot audit itself")
        require(digest(safe_path(root, editor["path"]).read_bytes()) == sha(editor["sha256"]), "Direct-editor definition mismatch")
    subject = record["subject_type"]
    if process in {INVESTIGATION, DECISION}:
        require((route == "enhancement") == (subject == ENHANCEMENT), "Subject/route mismatch")
    if process == REMEDIATION:
        require(subject == "FINDING", "Remediation is finding-led")
    if not admitting:
        return
    if process in {APPLICATION, VERIFICATION, REVIEW}:
        bindings = actors(root, record)
        role = {APPLICATION: "applier", VERIFICATION: "verifier", REVIEW: "reviewer"}[process]
        require(record["creator"]["definition"] == bindings[role], "Current actor differs from approved plan")
        approval = record["records"]["approval"]
        approved = reference(root, approval)
        require(approved is not None and approved["record_type"] == "gate-decision", "Approval decision record required")
        require(approved["payload"]["gate_type"] == "CORRECTIVE CHANGE APPROVAL", "Wrong approval gate")
        require(approved["payload"]["decision"] == "YES", "Explicit exact approval required")
        require(approved["payload"]["actors"] == bindings, "Approval actor bindings mismatch")
        require(approved["payload"]["targets"] == payload["targets"], "Approval target bindings mismatch")
        require(approved["records"]["proposal"] == record["records"]["proposal"], "Different approved proposal")
    if process == APPLICATION:
        allowed = {"HUMAN-REQUESTED ENHANCEMENT \u2014 PROPOSAL REQUIRED"} if subject == ENHANCEMENT else {"FINDING ACCEPTED \u2014 OTHER GOVERNED ARTIFACT CHANGE REQUIRED"}
        previous = predecessor(root, record, "decision", DECISION, allowed)
        require(previous["records"]["report"] == record["records"]["proposal"], "Application proposal is not the Decision's canonical report")
        if previous.get("schema_version") == VERSION:
            require(previous["payload"]["actors"] == payload["actors"], "Decision actor plan mismatch")
            require(previous["payload"]["targets"] == payload["targets"], "Decision target plan mismatch")
        if record["record_type"] == "attempt":
            target_set(root, payload["targets"], "base_sha256")
    elif process == VERIFICATION:
        previous = predecessor(root, record, "application", APPLICATION, {"APPLIED"})
        same_chain(previous, record, ("proposal", "approval", "decision"))
        target_set(root, payload["targets"], "after_sha256")
    elif process == REVIEW:
        previous = predecessor(root, record, "verification", VERIFICATION, {"PASS"})
        same_chain(previous, record, ("application", "proposal", "approval"))
        predecessor(root, record, "application", APPLICATION, {"APPLIED"})
        target_set(root, payload["targets"], "after_sha256")
    elif process == AUDIT and route == "post-amendment":
        previous = predecessor(root, record, "review", REVIEW, {"PASS"})
        same_chain(previous, record, ("verification", "application", "proposal", "approval"))
        previous = predecessor(root, record, "verification", VERIFICATION, {"PASS"})
        same_chain(previous, record, ("application", "proposal", "approval"))
        predecessor(root, record, "application", APPLICATION, {"APPLIED"})
    elif process == DECISION:
        expected = {"HUMAN-REQUESTED ENHANCEMENT CONTEXT ESTABLISHED"} if subject == ENHANCEMENT else FINDING_OUTCOMES - {"FINDING REJECTED", "EVIDENCE REQUIRED", "REQUIREMENT OR PLAN CLARIFICATION REQUIRED"}
        predecessor(root, record, "investigation", INVESTIGATION, expected)


def validate(root, record, scope):
    require(isinstance(record, dict), "JSON object record required")
    require(record["schema_version"] == VERSION, "Unsupported prospective schema")
    for key in ("record_identity", "attempt_id", "work_id", "created_at_utc", "clock_basis"):
        text(record[key], key)
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", record["work_id"]), "Invalid Work ID")
    require(record["feature"]["id"] == record["work_id"], "Feature/Work ID mismatch")
    invocation_id(record["attempt_id"])
    text(record["feature"]["type"], "Feature type")
    require(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z", record["created_at_utc"]), "UTC preparation time required")
    datetime.fromisoformat(record["created_at_utc"].replace("Z", "+00:00"))
    require(record["process"] in PROCESSES, "Unknown governance process")
    require(record["subject_type"] in {"FINDING", ENHANCEMENT}, "Unknown subject")
    if record["subject_type"] == ENHANCEMENT:
        require(not any(key in record["payload"] for key in ("finding_id", "finding_disposition", "defect_root_cause")), "Non-finding payload must not assert finding fields")
        require(record.get("finding_asserted", False) is False, "No finding is asserted for an enhancement")
    kind = record["record_type"]
    require(kind in {"attempt", "checkpoint", "evidence", "result", "gate-request", "gate-decision"}, "Unknown record type")
    require(record["output_scope"] == scope, "Explicit scope mismatch")
    work_scope = PREFIX + "\\" + record["work_id"] + "\\"
    if kind.startswith("gate-"):
        gate = text(record["payload"]["gate_id"], "Gate ID")
        invocation_id(gate)
        expected = work_scope + "human-gates\\" + gate
        if kind == "gate-decision":
            invocation_id(record["record_identity"])
            expected += "\\decisions"
    else:
        expected = work_scope + "attempts\\" + record["attempt_id"]
    require(scope == expected, "Record outside owning scope")
    safe_path(root, scope)
    require(record["helper_sha256"] == digest(Path(__file__).read_bytes()), "Unbound helper version")
    text(record["creator"]["role"], "Creator role")
    text(record["creator"]["runtime_identity"], "Current runtime identity")
    definition = record["creator"]["definition"]
    require(digest(safe_path(root, definition["path"]).read_bytes()) == sha(definition["sha256"]), "Creator definition changed")
    repository = project_config(root)["project"]["repository"]
    require(record["repository"]["id"] == repository, "Wrong canonical repository")
    require(os.path.normcase(record["repository"]["root"]) == os.path.normcase(str(root)), "Repository root mismatch")
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    require(record["repository"]["head"] == head, "Repository HEAD changed")
    status = subprocess.run(["git", "-C", str(root), "status", "--porcelain=v1", "-z", "--untracked-files=all"], check=True, capture_output=True).stdout
    require(record["repository"]["status"]["porcelain_sha256"] == digest(status), "Repository path/index status changed")
    origin = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], check=True, capture_output=True, text=True).stdout.strip()
    require(origin in {f"https://github.com/{repository}.git", f"https://github.com/{repository}", f"git@github.com:{repository}.git"}, "Unexpected canonical origin")
    for key in ("branch", "status", "concurrency_limits", "capability_evidence", "source_authority"):
        require(bool(record["repository"][key]), "Missing repository/qualification context: " + key)
    require(record["snapshot"], "Bounded current-state manifest required")
    snapshot_paths = set()
    for item in record["snapshot"]:
        require(item["path"].casefold() not in snapshot_paths, "Duplicate snapshot path")
        snapshot_paths.add(item["path"].casefold())
        path = safe_path(root, item["path"])
        require(type(item["present"]) is bool, "Snapshot presence must be boolean")
        require(path.exists() == item["present"], "Snapshot presence changed")
        if item["present"]:
            raw = path.read_bytes()
            require(type(item["bytes"]) is int and len(raw) == item["bytes"], "Snapshot byte count changed")
            require(digest(raw) == sha(item["sha256"]), "Snapshot fingerprint changed")
    require(CONFIG_PATH.casefold() in snapshot_paths, "Snapshot must bind the project configuration")
    require(isinstance(record["records"], dict), "Related-record map required")
    graph(root, record["records"])
    if kind == "attempt":
        require(record["record_identity"] == record["attempt_id"], "Attempt identity mismatch")
        start = record["stage_start"]
        for key in ("request", "response", "attributable_source", "scope"):
            text(start[key], "Fresh human stage-start " + key)
        require(start["response"].strip().lower() not in {"no", "pause", "cancel"}, "Stage-start denied")
        require(type(record["payload"]["new_work"]) is bool, "Explicit reservation mode required")
        if record["payload"]["new_work"]:
            new_work(root, record, scope)
        else:
            reservation = reference(root, record["records"]["reservation"])
            require(reservation is not None and reservation["work_id"] == record["work_id"], "Invalid Work ID reservation")
    else:
        attempt = reference(root, record["records"]["attempt"])
        require(attempt is not None and attempt["attempt_id"] == record["attempt_id"], "Wrong owning attempt")
        require(attempt["work_id"] == record["work_id"] and attempt["process"] == record["process"], "Owning attempt mismatch")
        require(attempt["creator"]["definition"] == definition, "Another actor's record")
    if kind == "checkpoint":
        require(re.fullmatch(r"\d{3}", record["payload"]["sequence"]), "Checkpoint sequence required")
        for key in ("last_safe_boundary", "partial_effects", "unfinished_work", "continuation_prerequisites"):
            require(bool(record["payload"][key]), "Checkpoint field missing: " + key)
    outcome = record.get("outcome")
    if kind == "result":
        require(record["status"] in {"COMPLETED", "FAILED", "INTERRUPTED", "CANCELLED"}, "Unknown termination status")
        allowed = OUTCOMES.get(record["process"])
        if record["process"] == INVESTIGATION:
            allowed = {"HUMAN-REQUESTED ENHANCEMENT CONTEXT ESTABLISHED", "EVIDENCE REQUIRED"} if record["subject_type"] == ENHANCEMENT else FINDING_OUTCOMES
        elif record["process"] == DECISION:
            allowed = ENHANCEMENT_DECISIONS if record["subject_type"] == ENHANCEMENT else DECISION_OUTCOMES
        require(outcome in allowed, "Wrong process/subject outcome")
        require(record["status"] == "COMPLETED" or outcome not in SUCCESS, "Failure cannot claim success")
        for name in ("report", "evidence"):
            require(record["records"][name]["work_id"] == record["work_id"], "Wrong output Work ID")
            reference(root, record["records"][name])
        text(record["next_permitted_action"], "Next permitted action")
        require(isinstance(record["unresolved"], list), "Explicit unresolved list required")
        if outcome in SUCCESS:
            require(not record["unresolved"], "Successful outcome has unresolved items")
    admitting = kind == "attempt" or (kind == "result" and outcome in SUCCESS)
    check_stage(root, record, admitting)
    if kind in {"attempt", "result"}:
        expected_rules = {f"T{number:02}" for number in COMMON_RULES | STAGE_RULES[record["process"]]}
        assessments = record["assessments"]
        require(set(assessments) == expected_rules, "Incomplete rule-assessment coverage")
        for rule, assessment in assessments.items():
            require(assessment["disposition"] in {"SATISFIED", "NOT APPLICABLE", "UNRESOLVED"}, "Invalid assessment: " + rule)
            text(assessment["rationale"], rule + " rationale")
            require(isinstance(assessment["evidence"], list), rule + " evidence list required")
            for ref in assessment["evidence"]:
                reference(root, ref)
            if admitting:
                require(assessment["disposition"] != "UNRESOLVED", "Unresolved admission rule: " + rule)
    if kind.startswith("gate-"):
        for key in ("gate_type", "exact_subject", "scope", "prerequisites"):
            require(bool(record["payload"][key]), "Gate request/decision field required: " + key)
        if kind == "gate-decision":
            payload = record["payload"]
            require(payload["decision"] in {"YES", "NO", "CONDITIONAL", "UNCLEAR"}, "Unknown decision classification")
            for key in ("verbatim_response", "attributable_source", "conditions", "decision_time_basis", "authenticity_assessment"):
                require(bool(payload[key]), "Preserved Human evidence missing: " + key)
            require(payload["verbatim_response"].strip().lower() not in {"start", "continue", "proceed"}, "Stage-start is not substantive approval")
            reference(root, record["records"]["request"])
    if kind == "result" and record["process"] == DECISION and outcome.endswith("PROPOSAL REQUIRED"):
        report = safe_path(root, record["records"]["report"]["path"]).read_text(encoding="utf-8-sig")
        require(DISCLOSURE in report, "Exact canonical proposal disclosure missing")
        bindings = actors(root, record)
        require(definition == bindings["preparer"], "Proposal creator differs from its preparer binding")
        require(record["payload"]["targets"], "Exact prospective target set required")
    if kind == "result" and record["process"] == APPLICATION and outcome == "APPLIED":
        target_set(root, record["payload"]["targets"], "after_sha256")
        require(not record["unresolved"], "Successful Application has unresolved items")
    if kind == "result" and record["process"] in {VERIFICATION, REVIEW} and outcome == "PASS":
        assurance = record["payload"]["assurance"]
        require(assurance["mode"] in {"PROCEDURAL", "TECHNICAL"}, "Explicit assurance mode required")
        for key in ("operation_evidence", "check_boundaries", "concurrency_evidence", "coverage_limits"):
            require(bool(assurance[key]), "Missing non-mutation evidence: " + key)
        if assurance["mode"] == "PROCEDURAL":
            report = safe_path(root, record["records"]["report"]["path"]).read_text(encoding="utf-8-sig")
            require(DISCLOSURE in report, "Procedural assurance disclosure missing")
    if kind == "result" and record["process"] == AUDIT and outcome == "CONSISTENT":
        audit_clean(record)
    if kind == "result" and record["process"] == REMEDIATION:
        audit = predecessor(root, record, "audit", AUDIT) if "audit" in record["records"] else None
        if outcome == "COMPLETE":
            require(audit is not None and audit["outcome"] == "CONSISTENT", "Remediation requires clean final Audit")
            audit_clean(audit)
        if audit is not None:
            ref = record["records"]["audit"]
            report = safe_path(root, record["records"]["report"]["path"]).read_text(encoding="utf-8-sig")
            require(all(value in report for value in (ref["path"], ref["identity"], ref["sha256"])), "Remediation report lacks Audit-result terminal anchor")
        else:
            require(outcome in {"BLOCKED", "PAUSED"} and bool(record["unresolved"]), "Missing Audit requires explicit blocked/paused evidence")
    return {
        "structural_checks": "PASS",
        "actor_assessments": "SUPPLIED; NOT INDEPENDENTLY AUTHENTICATED",
        "authority_granted": False, "global_bypass_prevention": False,
    }


def publish(root, draft, record, scope):
    kind = record["record_type"]
    names = {"attempt": "attempt.json", "result": "result.json", "evidence": "evidence.json", "gate-request": "request.json"}
    name = names.get(kind)
    if kind == "checkpoint":
        name = "checkpoint-" + record["payload"]["sequence"] + ".json"
    if kind == "gate-decision":
        name = record["record_identity"] + ".json"
    final = safe_path(root, scope + "\\" + name)
    require(draft.parent == final.parent and draft.name.endswith(".partial"), "Same-directory .partial draft required")
    require(not final.exists(), "Final record exists; no overwrite")
    before = draft.read_bytes()
    require(load(before) == record, "Draft changed after validation")
    validate(root, record, scope)
    with draft.open("r+b") as stream:
        require(stream.read() == before, "Draft changed during publication")
        stream.flush()
        os.fsync(stream.fileno())
    os.rename(draft, final)
    require(final.read_bytes() == before, "Published readback mismatch; preserve actual state")
    return {"path": str(final.relative_to(root)), "identity": record["record_identity"], "sha256": digest(before)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--scope", required=True)
    parser.add_argument("--draft", required=True)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args(argv)
    try:
        require(os.name == "nt" and sys.version_info[:2] == (3, 14), "Initial support: CPython 3.14 on Windows only")
        root = Path(args.repository).absolute()
        require(root.is_dir() and not root.is_symlink(), "Repository root missing or linked")
        for ancestor in (root, *root.parents):
            require(not ancestor.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT, "Linked root ancestor")
        require(ctypes.windll.kernel32.GetDriveTypeW(root.anchor) == 3, "Local fixed drive required")
        draft = safe_path(root, args.draft)
        record = load(draft.read_bytes())
        checks = validate(root, record, args.scope)
        publication = publish(root, draft, record, args.scope) if args.publish else None
        print(json.dumps({"ok": True, **checks, "publication": publication}, sort_keys=True))
        return 0
    except (Invalid, OSError, UnicodeError, KeyError, TypeError, AttributeError, RecursionError, ValueError, subprocess.CalledProcessError) as error:
        print(json.dumps({"ok": False, "error_type": type(error).__name__, "error": str(error), "authority_granted": False, "partial_effects": "Inspect draft/final paths; no rollback attempted"}, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
