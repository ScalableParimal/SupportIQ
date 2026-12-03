"""Advisory SDLC process metrics, governance amendment analytics and improvement feedback
(SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md §46.7 and §46.8).

Every figure is derived on demand from the published records; nothing is stored. Metrics describe
the process, never people: no actor, approver or author is counted. Metrics are not a gate,
approval, verification, acceptance or performance measure, and they never block product work.
"""

import argparse
from datetime import datetime
import importlib.util
import json
from pathlib import Path
import statistics
import sys


def _load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


evidence = _load("sdlc_evidence")
policy_tool = _load("sdlc_policy")

ADVISORY = "Advisory process metrics only; not a gate, approval or per-person measure."
CORRECTIVE = {"Finding Investigation", "Corrective Change Decision"}
TRIAGE_GATE = "gate-framework-improvement-triage"
TRIAGE_TYPE = "FRAMEWORK_IMPROVEMENT_TRIAGE"


def parse_time(value):
    for pattern in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ"):
        try:
            return datetime.strptime(str(value), pattern)
        except ValueError:
            continue
    return None


def hours(entries):
    times = [t for t in (parse_time(e["created"]) for e in entries) if t]
    return round((max(times) - min(times)).total_seconds() / 3600, 2) if len(times) > 1 else None


def bump(counter, key, amount=1):
    key = key if key is not None else "unrecorded"
    counter[key] = counter.get(key, 0) + amount


def work_metrics(entries):
    attempts, outcomes, severities, findings_by_process, decisions, context = {}, {}, {}, {}, {}, {}
    for entry in entries:
        if entry["kind"] == "attempt":
            bump(attempts, entry["process"])
            for key in ("execution_profile", "entry_type", "change_tier"):
                if key in entry["context"]:
                    context.setdefault(key, entry["context"][key])
            pin = entry["context"].get("framework")
            if isinstance(pin, dict):
                context.setdefault("framework_version", pin.get("version"))
        elif entry["kind"] == "result":
            bump(outcomes, f"{entry['process']}: {entry['outcome']}")
        elif entry["kind"] == "gate-decision":
            bump(decisions, entry["decision"])
        for finding in entry["findings"]:
            bump(severities, str(finding.get("severity", "")).upper() or None)
            bump(findings_by_process, entry["process"])
    return {
        "elapsed_hours": hours(entries),
        "attempts_by_process": attempts,
        "rework_by_process": {p: n - 1 for p, n in attempts.items() if n > 1},
        "corrective_attempts": sum(n for p, n in attempts.items() if p in CORRECTIVE),
        "results_by_outcome": outcomes,
        "findings_by_severity": severities,
        "findings_by_process": findings_by_process,
        "gate_decisions": decisions,
        "context": context,
    }


def by_work_id(view, root_name):
    grouped = {}
    for entry in view["records"]:
        if entry["root"] == root_name and entry["work_id"]:
            grouped.setdefault(entry["work_id"], []).append(entry)
    return grouped


def aggregate(items):
    totals = {"work_ids": len(items), "attempts": 0, "rework": 0, "corrective_attempts": 0,
              "findings_by_severity": {}, "gate_decisions": {}, "by_context": {}}
    elapsed = [m["elapsed_hours"] for m in items.values() if m["elapsed_hours"] is not None]
    for metrics in items.values():
        totals["attempts"] += sum(metrics["attempts_by_process"].values())
        totals["rework"] += sum(metrics["rework_by_process"].values())
        totals["corrective_attempts"] += metrics["corrective_attempts"]
        for key, value in metrics["findings_by_severity"].items():
            bump(totals["findings_by_severity"], key, value)
        for key, value in metrics["gate_decisions"].items():
            bump(totals["gate_decisions"], key, value)
        for key, value in metrics["context"].items():
            bump(totals["by_context"].setdefault(key, {}), value)
    totals["median_elapsed_hours"] = statistics.median(elapsed) if elapsed else None
    return totals


def product(root, work_id=None):
    grouped = by_work_id(evidence.discover(root), "product")
    if work_id:
        grouped = {work_id: grouped.get(work_id, [])}
    items = {w: work_metrics(entries) for w, entries in sorted(grouped.items())}
    return {"advisory": ADVISORY, "summary": aggregate(items), "work_ids": items}


def amendments(root):
    grouped = by_work_id(evidence.discover(root), "governance")
    items, audits = {}, []
    for work_id, entries in sorted(grouped.items()):
        if any(e["context"].get("kind") == evidence.PROPOSAL_KIND for e in entries):
            continue
        metrics = work_metrics(entries)
        metrics["verification_and_review"] = {k: v for k, v in metrics["results_by_outcome"].items()
                                              if "Verification" in k or "Review" in k}
        items[work_id] = metrics
        audits += [{"created": e["created"], "work_id": work_id, "outcome": e["outcome"]}
                   for e in entries if e["kind"] == "result" and e["process"] and "Audit" in e["process"]]
    summary = aggregate(items)
    summary["by_tier"] = summary["by_context"].get("change_tier", {})
    return {"advisory": ADVISORY, "summary": summary,
            "audit_trend": sorted(audits, key=lambda a: a["created"] or ""), "work_ids": items}


def proposals(root):
    view = evidence.discover(root)
    grouped = by_work_id(view, "governance")
    rows = []
    for work_id, entries in sorted(grouped.items()):
        decision = next((e for e in sorted(entries, key=lambda e: e["created"] or "", reverse=True)
                         if e["kind"] == "gate-decision" and e["gate_type"] == TRIAGE_TYPE), None)
        for entry in entries:
            if entry["context"].get("kind") != evidence.PROPOSAL_KIND:
                continue
            payload = evidence.records.load((Path(root) / entry["path"]).read_bytes())["payload"]
            rows.append({"work_id": work_id, "path": entry["path"], "created": entry["created"],
                         "summary": payload.get("summary"), "affected_paths": payload.get("affected_paths", []),
                         "source": payload.get("source"),
                         "triage": (decision or {}).get("context", {}).get("triage_decision") or ("DECIDED" if decision else "PENDING")})
    return rows


def triage(root, work_id):
    loaded = policy_tool.load(root)
    found = [row for row in proposals(root) if row["work_id"] == work_id]
    if not found:
        return {"error": f"no framework-improvement-proposal for Work ID {work_id}"}
    paths = sorted({p for row in found for p in row["affected_paths"]})
    try:
        tier = policy_tool.tier(loaded, paths)
    except policy_tool.PolicyError as error:
        return {"error": str(error)}
    return {
        "advisory": "Proposed classification only; the Human decides ACCEPT, DEFER or REJECT.",
        "work_id": work_id, "affected_paths": paths, "proposed_tier": tier.get("proposed_tier"),
        "route": tier.get("route"), "minimum_version_class": tier.get("minimum_version_class"),
        "classification_note": tier.get("error") or tier.get("note"),
        "decisions": loaded["framework_evolution"]["feedback"]["decisions"],
        "record_decision_as": {"gate_id": TRIAGE_GATE, "gate_type": TRIAGE_TYPE, "payload.triage_decision": "ACCEPT | DEFER | REJECT"},
        "next_if_accepted": loaded["framework_evolution"]["feedback"]["triage"],
        "blocks_product_work": False,
    }


def template(work_id):
    stamp = "<YYYYMMDDTHHMMSSZ>-<uuid4>"
    base = {"schema_version": evidence.SCHEMA, "record_identity": stamp, "attempt_id": stamp, "work_id": work_id,
            "process": "Framework Improvement Feedback", "created_at_utc": "<UTC ISO 8601 Z>", "records": {}}
    return {
        "attempt": {**base, "record_type": "attempt", "inputs": [],
                    "payload": {"stage_start": {"request": "<Human request to record feedback>", "response": "<verbatim>",
                                                "source": "<attributable source>", "scope": work_id}}},
        "evidence": {**base, "record_type": "evidence", "inputs": [], "inputs_reason": "<why no inputs, or list them>",
                     "payload": {"kind": evidence.PROPOSAL_KIND, "summary": "", "problem": "", "proposal": "",
                                 "affected_paths": ["<framework path>"], "source": "<post-release review | report | metric | observation>"}},
        "location": f"{evidence.ROOTS['governance']}/{work_id}/attempts/{stamp}/attempt.json and evidence-proposal.json",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repository", default=".", help="Repository root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("product", help="Product process metrics (JSON)")
    command.add_argument("--work-id")
    commands.add_parser("amendments", help="Governance amendment analytics (JSON)")
    feedback = commands.add_parser("feedback", help="Framework Improvement Proposals").add_subparsers(dest="action", required=True)
    feedback.add_parser("list", help="List proposals and their triage state")
    command = feedback.add_parser("triage", help="Propose a tier and version class for a proposal")
    command.add_argument("--work-id", required=True)
    command = feedback.add_parser("template", help="Print record skeletons for a new proposal")
    command.add_argument("--work-id", required=True)
    args = parser.parse_args(argv)
    root = Path(args.repository).resolve()
    if args.command == "product":
        result = product(root, args.work_id)
    elif args.command == "amendments":
        result = amendments(root)
    elif args.action == "list":
        result = {"advisory": ADVISORY, "proposals": proposals(root)}
    elif args.action == "triage":
        result = triage(root, args.work_id)
    else:
        result = template(args.work_id)
    print(json.dumps(result, indent=2))
    return 2 if isinstance(result, dict) and result.get("error") else 0


if __name__ == "__main__":
    raise SystemExit(main())
