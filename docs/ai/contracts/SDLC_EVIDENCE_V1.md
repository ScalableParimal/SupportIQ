# SDLC evidence record contract v1

## Authority and boundary

This is the shared evidence-record reference under `SDLC_ARTIFACT_GOVERNANCE.md`
§41 and `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §30.1. It is not an
independent authority, lifecycle stage, registry or approval channel. Follow
the three Masters and the applicable process bundle; stop on conflict.

It defines one common core for structured records in both persistence roots,
so that one read-only utility, `scripts/sdlc_evidence.py`, can validate,
discover, assess currency and summarize resume state. Governance-subject
records that use `docs/ai/contracts/GOVERNANCE_RECORDS_V2.md`
(`sdlc-governance/2`) already satisfy this core and keep their stricter rules
and helper. New product-subject records use `sdlc-evidence/1`. Records that
predate either schema are historical: they are read where possible, reported
as `UNVERIFIABLE` when they lack the core, and never rewritten or migrated.

The utility is advisory and bypassable. Its output is a derived view
regenerated on demand. It never stores an index or cache, and its
classifications are not validation of semantic correctness, Human Approval,
verification, acceptance or a stage-start.

## Common core

Every `sdlc-evidence/1` record is UTF-8 JSON without duplicate keys or
non-finite numbers and contains:

| Key | Meaning |
|---|---|
| `schema_version` | Exact `sdlc-evidence/1` |
| `record_type` | `attempt`, `checkpoint`, `evidence`, `result`, `gate-request` or `gate-decision` |
| `record_identity` | Stable identity; timestamp-plus-UUID as in §30.1 |
| `work_id` | Stable lowercase kebab-case Work ID equal to the record's Work ID directory |
| `process` | Exact governed process name |
| `created_at_utc` | Actual UTC preparation time (ISO 8601, `Z`) |
| `inputs` | List of every evaluated input: `path` (repository-relative), `present` (boolean) and, when present, `sha256` of the raw bytes. Required for `evidence` and `result`; may be empty only with `inputs_reason` |
| `records` | Map of named references; each has `work_id`, `path`, `identity`, `sha256` |
| `payload` | Process-specific content |

Additional fields by record type:

- `attempt`: `attempt_id` (equal to `record_identity`) and `payload.stage_start`
  with the actual request, response, attributable source and scope.
- `checkpoint`: `attempt_id`, `payload.sequence` (zero-padded decimal),
  `payload.last_safe_boundary`, `payload.unfinished_work`,
  `payload.continuation_prerequisites`.
- `evidence` and `result`: `attempt_id`; a `result` adds `payload.status`
  (`COMPLETED`, `FAILED`, `INTERRUPTED`, `CANCELLED`), the exact
  `payload.outcome`, `payload.unresolved` (list) and
  `payload.next_permitted_action`, and binds its canonical report as
  `records.report`.
- `gate-request` and `gate-decision`: `payload.gate_id`, `payload.gate_type`
  and `payload.exact_subject`; a decision adds `payload.decision` (`YES`, `NO`,
  `CONDITIONAL`, `UNCLEAR`), `payload.verbatim_response`,
  `payload.attributable_source` and binds `records.request`.

Paths in `inputs` and `records` are repository-relative; the utility accepts
either separator. For `sdlc-governance/2` records, `snapshot` is read as
`inputs`.

## Optional context fields (framework 2.4.0)

These payload fields are optional and additive. A record without them stays
valid, and its meaning is unchanged. When present they are validated:

- `attempt` `payload.framework`: the framework pin under
  `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §46.4, as an object with `version`
  (`MAJOR.MINOR.PATCH`), `manifest_sha256` (SHA-256 of
  `docs/ai/FRAMEWORK_MANIFEST.json`) and `commit` (full commit in which that
  manifest is present). Record it on the first attempt of every new Work ID;
  later attempts of the same Work ID repeat the same values.
- `attempt` `payload.execution_profile`: `STANDARD`, `STREAMLINED` or
  `MINIMAL`, as confirmed by the Human (§44.3).
- `attempt` `payload.entry_type`: `NEW_PRODUCT`, `CHANGE`,
  `OPERATIONAL_INCIDENT` or `RETIREMENT` (§45.2).
- `attempt` `payload.change_tier`: `T0`, `T1` or `T2` for a governance change
  (§44.4).
- `evidence` with `payload.kind` equal to `framework-improvement-proposal`
  (process `Framework Improvement Feedback`, §46.8): `payload.summary`,
  `payload.problem`, `payload.proposal`, `payload.affected_paths` (list of
  framework paths), `payload.source` (for example a post-release review,
  report, metric or Human observation) and optional `payload.origin_repository`.
- `gate-decision` with `payload.gate_type` equal to `FRAMEWORK_IMPROVEMENT_TRIAGE`
  (gate `gate-framework-improvement-triage`): the Human triage decision for a
  proposal in the same Work ID, with `payload.triage_decision` `ACCEPT`,
  `DEFER` or `REJECT` in addition to the usual decision fields.

`scripts/sdlc_metrics.py` reads these fields. Metrics are advisory and never
used as a gate, approval or per-person measure.

## Findings

A record that reports findings lists them in `payload.findings`. Each entry has
`finding_id` (the report-local ID), `subject_path`, `category`, `severity` and
`statement`. The utility derives a finding fingerprint:

```text
sha256( lower(subject_path with "/" separators) | upper(category) | normalized statement )
```

The normalized statement is lowercase with every run of non-alphanumeric
characters replaced by one space. Equal fingerprints are `EXACT` duplicate
candidates. The same subject and category with a similar statement (ratio at
least 0.85) are `POSSIBLE` candidates. Both are advisory: the utility never
merges, closes, renumbers or rewrites a finding. The original Finding ID and
report remain the identity, and the investigating actor decides.

## Supersession and inheritance

- A record supersedes another only by an explicit `records.supersedes`
  reference with the governing reason in `payload.supersession_reason`.
  Timestamps or newer versions alone never supersede.
- A new record may reuse earlier evidence instead of re-collecting it by
  binding it as `records.inherited_<name>`. Reuse is strict: the inherited
  record must be `CURRENT` (below) when the new record is validated, and the
  new record still lists its own `inputs`. Inheritance reuses observed
  evidence only. It never carries an approval, verification or acceptance to
  a changed artifact (`SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §24–§25), and
  it does not narrow any complete-scope check.

## Currency

The utility classifies each `evidence` and `result` record:

| Currency | Condition |
|---|---|
| `CURRENT` | Every input still has its recorded presence and SHA-256, every reference resolves with a matching SHA-256, and no record supersedes it |
| `STALE` | At least one input or referenced file changed or disappeared; the changed paths are listed |
| `SUPERSEDED` | Another valid record supersedes it explicitly |
| `UNVERIFIABLE` | The record lacks the common core or recorded inputs, or cannot be parsed |

`CURRENT` means only that the recorded evidence still describes the current
files. Its applicability to the current approved Requirement, Plan, gate and
state remains the actor's judgment under §30.1 and Orchestrator O9.5.

## Resume and status

`status` summarizes every Work ID. `resume --work-id <id>` reports, for one
Work ID: attempts with their terminal result or last checkpoint
(`INCOMPLETE`, liveness unknown), open gate requests without a decision,
leftover `.partial` files, the latest non-superseded result per process with
its currency, stale evidence with its changed paths, duplicate-finding
candidates and the suggested next action. The suggestion is advisory. The
resuming actor still validates the records, current authority and
preconditions, and obtains any required stage-start.

## Commands

```powershell
python scripts/sdlc_evidence.py validate <record.json-or-.partial>
python scripts/sdlc_evidence.py discover
python scripts/sdlc_evidence.py status
python scripts/sdlc_evidence.py resume --work-id <work-id>
python scripts/sdlc_evidence.py stale
python scripts/sdlc_evidence.py duplicates
```

Add `--repository <root>` before the command for another checkout and `--json`
for machine-readable output. `validate` exits 0 when valid and 2 when invalid.
All commands are read-only.
