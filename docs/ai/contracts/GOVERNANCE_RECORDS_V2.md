# Prospective governance JSON record contract v2

## Authority and boundary

This is the shared record-format reference under SDLC_ARTIFACT_GOVERNANCE.md section 39, not an independent authority or additional lifecycle stage. It applies only after the amendment's required assurance and prospective Master adoption. Follow the three Masters and the applicable process bundle. Stop on conflict; never weaken those rules to make a record validate.

The helper is explicitly invoked, repository-local and bypassable. Its structural PASS is neither semantic PASS nor authentication of a Human decision. Actual human responses, approval authority, conditions, subject applicability, role independence, current capabilities, meaningful concurrency/operation coverage, findings and completeness remain independently assessed by the responsible actor. This design does not intercept other tools or prove that recorded prior operations occurred. No hook registration, technical source-write exclusion or protection against same-principal tampering is claimed.

Initial support: CPython 3.14, Windows, the canonical repository identified by `docs\ai\config\sdlc-project.json`, local fixed-drive checkout, non-reparse paths shorter than 260 characters. No third-party Python packages. Git CLI is required for repository identity/HEAD observations; the helper makes no network calls. Unsupported conditions fail explicitly. Local publication is not remote durability. Another runtime, filesystem arrangement or multi-root configuration is not supported merely because Python can start.

## Native structured envelope

Every new structured record has these keys. UTF-8 JSON has no duplicate property names or non-finite numbers. All strings below are actual values, not placeholders.

| Key | Required shape and meaning |
|---|---|
| `schema_version` | Exact string `sdlc-governance/2` (framework-owned; not product-specific) |
| `record_type` | `attempt`, `checkpoint`, `evidence`, `result`, `gate-request`, or `gate-decision` |
| `record_identity` | Stable identity; attempt records use `attempt_id`; other identities identify their actual record. Preserve timestamp-plus-UUID identity generation and zero-padded local checkpoint numbering under section 30.1 |
| `work_id`, `feature` | Stable lowercase kebab-case Work ID; `feature` has agreeing `id` and descriptive `type`; no invented product Requirement or Plan |
| `attempt_id` | Owning actor's current timestamp-plus-UUID invocation |
| `process`, `subject_type` | One of the seven exact helper process labels; subject is `FINDING` or `HUMAN-REQUESTED GOVERNANCE ENHANCEMENT (NON-FINDING)` |
| `creator` | `role`, current `runtime_identity`, and `definition` object with repository-relative `path` plus content `sha256`; this is current actor evidence, not a display-name substitution |
| `created_at_utc`, `clock_basis` | This individual record's actual UTC preparation sample and basis. An optional exact publication time must have separate actual evidence; it is not inferred |
| `output_scope` | Exact authorized actor-owned attempt or gate directory, also explicitly supplied on the command line |
| `helper_sha256` | Exact approved effective helper source bytes in use; the helper compares its own bytes, but independent approval/applicability remains actor-assessed |
| `repository` | `id` equals `project.repository` in `docs\ai\config\sdlc-project.json` and the canonical `origin`; exact absolute `root`; full current `head`; nonempty `branch`, `status`, `concurrency_limits`, `capability_evidence`, `source_authority`. `status.porcelain_sha256` hashes the exact stdout bytes of `git status --porcelain=v1 -z --untracked-files=all`, sampled after the draft path exists. This captures relevant index/path-set changes; it is not content coverage. The publication's own .partial-to-final path change is an expected explicit own-output effect, not source mutation |
| `snapshot` | Nonempty list: `path`, boolean `present`, and, for present files, integer `bytes` and raw-byte `sha256`. Cover all actual evaluated inputs, relevant expected absences, source/index/path-set evidence and exact exclusions. The snapshot must include `docs\ai\config\sdlc-project.json`. The actor establishes complete scope; helper checks supplied entries, not omniscient coverage |
| `records` | Named related-record map; each reference has `work_id`, `path`, `identity`, `sha256`. Use canonical Windows relative paths. Final references must already resolve and hash correctly |
| `payload` | Process/record-specific fields below, including explicit route |

No own-report or future-result SHA-256 is required before those bytes exist. Planned future actors are identities only, not references to fabricated attempts. Resolved historical records retain their historical schema; helper checks their reference identity/hash and directly used process/outcome fields, not blanket v2 conformance.

Unknown required data is not a default and not N/A. At applicable rule assessments use `UNRESOLVED` with the actual uncertainty; do not unlock an admitting stage or successful result. At truly inapplicable assessments use `NOT APPLICABLE` and a reason. Do not use an empty object/string as fake evidence.

### Attempt, checkpoint, result

An `attempt` includes `stage_start` with actual `request`, `response`, `attributable_source` and `scope`, distinct from formal approval. Its `payload.new_work` is boolean. First reservation uses true, collision-checks both roots and publishes `attempt.json` without overwrite; continuing work uses false and a valid `records.reservation` reference. This includes a brand-new enhancement; do not demand a previous reservation before its first publication. Allocation and pre-authorization collision checking remain actor obligations; the helper repeats collision checking before first publication.

Other records reference their own published attempt as `records.attempt`; current process, Work ID and creator definition must match. A checkpoint additionally has `payload.sequence` as three decimal digits, `last_safe_boundary`, `partial_effects`, `unfinished_work`, and `continuation_prerequisites`. State actual none/N/A explicitly; record liveness and unresolved competing attempts, not inferred success or death.

A `result` additionally has `status` (`COMPLETED`, `FAILED`, `INTERRUPTED`, `CANCELLED`), exact process/subject `outcome`, `unresolved` list, `next_permitted_action`, and `records.report` / `records.evidence` binding its own durable canonical report and evidence. Completed execution may have an unsuccessful outcome; it is not a successful handoff. A failed/interrupted attempt cannot claim a successful outcome.

`APPLIED`, `PARTIAL FAILURE`, `CANNOT COMPLETE` are the v2 Application outcome vocabulary. Remediation uses `COMPLETE`, `CONTINUING`, `PAUSED`, `BLOCKED`. Other process outcome labels are preserved exactly from their Guidelines, including the distinction between `CANNOT COMPLETE AUDIT` and assurance `CANNOT COMPLETE`; the helper source enumerates them. No result is Human Approval.

### Routes and predecessor rules

| Process | `payload.route` | Admitting prerequisite |
|---|---|---|
| Governance Audit | `bootstrap`, `standalone`, `inherited`, `post-amendment` | Bootstrap only under actual first-use external decision; inherited unchanged set has no fabricated Application; post-amendment requires Application APPLIED -> distinct Verification PASS -> distinct Review PASS plus fresh stage-start |
| Governance Remediation | `finding-cycle` | Actual current complete Audit, finding source and history; not a non-finding capability route |
| Finding Investigation | `finding` / `enhancement` | Appropriate actual finding or separately authorized Human enhancement; reserved Work ID except first authorized reservation |
| Corrective Change Decision & Plan Update | `finding` / `enhancement` | Appropriate current Investigation outcome. Enhancement requires CONTEXT ESTABLISHED; finding rejection/missing evidence/clarification cannot be treated as an implementation-ready decision input |
| Governance Amendment Application | `amendment` | Actual exact approval, designated distinct actor, current Decision and its proposal; separate start; all bases before first write |
| Independent Governance Verification | `amendment` | Complete successful Application, separate start, current independent actor |
| Independent Governance Review | `amendment` | Independent Verification PASS, complete Application and separate start, distinct current reviewer |

After DIRECT_EDIT under Master section 47, use `bootstrap` or `standalone` with `payload.framework_change_route` `DIRECT_EDIT`, `payload.direct_edit_request` containing actual `source` and framework-only `scope`, and `payload.direct_editor` containing its definition `path`/`sha256`. The creator is the distinct read-only auditor. No intermediate Application/Verification/Review predecessors are required or fabricated. All ordinary Audit authorization, snapshot, record publication and full-coverage criteria remain binding; a bootstrap is not loop authorization. The helper rejects self-audit and misuse of this marker on another process or on `post-amendment`.

Required related result names are `decision`, `application`, `verification`, `review`, `audit` and `investigation` as relevant. Native predecessor chains must agree on exact proposal/approval and the Application/Verification/Review references relevant to that transition; unrelated passing results in the same Work ID do not form a chain. Historical cross-record relationship interpretation remains an explicitly evidenced actor assessment, not an automatic assertion of v2 conformance. A terminal Remediation report must include the final Audit-result path, identity and recomputed SHA-256, including when its findings list is empty; its result then binds its own report. The Audit report never requires a hash of itself or its future result. A blocked/paused Remediation may record an unavailable Audit only with an explicit unresolved condition; it cannot complete.

For Application/Verification/Review, `payload.actors` has exactly `preparer`, `applier`, `verifier`, `reviewer`, each a definition path/hash. These are four distinct roles. Current creator matches its planned role. Application uses the separately designated application role, not the product Orchestrator or a self-editing Remediation actor. The approved exceptional Remediation self-definition route remains a distinct expressly approved authority case; the generic Application role does not acquire self-edit authority. Never fabricate future attempts. Each actual actor binds current qualification in its own invocation.

`payload.targets` lists exact paths with `base_sha256` and `after_sha256`; null base means explicitly approved new-file absence. For Application admission every base is checked; successful Application and assurance check each actual after hash. `records.approval` binds a `gate-decision` whose `payload.gate_type` is `CORRECTIVE CHANGE APPROVAL`, decision is YES, and actors, target list and `records.proposal` agree exactly. Actor independently verifies the approved report actually contains those exact contents and checks all bases immediately before the first source write. The helper is not the source applier and cannot attest to a prior write order it did not mediate.

A Decision result requiring an enhancement proposal contains those exact actor/target bindings and the mandatory disclosure in its own canonical report. Planned identities must be actual approved paths/hashes at their later stages. Exact approval, designation and stage-start are not interchangeable. Every other pending decision/readiness boundary is reported truthfully.

A passing Verification/Review result additionally has `payload.assurance`: `mode` (`PROCEDURAL` or `TECHNICAL`) and nonempty `operation_evidence`, `check_boundaries`, `concurrency_evidence`, `coverage_limits`. Procedural PASS retains the exact conditional disclosure in its canonical report. This data does not by itself prove actual technical exclusion or complete events. Before success, independently reconcile initial/meaningful/final manifests and source/path/index changes, using only exact own-output exclusions; if evidence is missing or conflicting record UNRESOLVED and CANNOT COMPLETE. Technical mode requires actual separately established runtime evidence and may not be inferred from declared ACLs.

For an Audit CONSISTENT result, `payload.core` is exactly `{"expected":52,"found":52,"assessed":52}`; `payload.counts` has nonnegative integer values for critical, high, medium, low, ambiguities, missing_governance_controls, unsupported_governance_controls, broken_references, all zero for CONSISTENT. `payload.groups` has exactly the named groups from Master section 42. Framework Direct Edit is assessed within Governance Amendment Application, not an added group. Each group has integer `expected`, `present`, `assessed`, exact `result`, and nonempty `source_evidence`; a clean group requires equal positive counts and PASS, with actual source/evidence/check coverage independently assessed. Uninvoked execution records can be N/A only with definitions assessed. No unassessed group passes and mechanisms never inflate the 52 count.

### Existing Human gates

Gate records use the requesting process and its own attempt, not an eighth AI process. Both request and decision payloads have `gate_id`, `gate_type`, `exact_subject`, `scope`, `prerequisites`. A decision adds `decision` (`YES`, `NO`, `CONDITIONAL`, `UNCLEAR`), actual `verbatim_response`, `attributable_source`, actual `conditions` (or explicit NONE), `decision_time_basis` and the responsible actor's `authenticity_assessment`. Bind the exact original request as `records.request`, with all gate-specific report/target/actor evidence. The decision's actual supplied timestamp is retained when available; the record's own preparation time is separate. A transcription cannot create a decision.

Patch approval, fresh process start, baseline/root adoption, acceptance and Commit/Push authorization remain distinct. No generic YES creates a missing gate. Only a genuine exact attributable decision with current applicability may satisfy a gate. Start/continue/proceed responses cannot be relabeled substantive approval. Conditions, revocation, source availability, authority and decision intent require independent actor evaluation. No additional generic risk-acceptance gate is added.

### Full branch/exception assessment

The human-approved proposal's transition inventory T01-T50 is the initial explicit checklist, owned by existing Master/process rules rather than an alternative lifecycle. Its source is the non-finding Investigation report at `docs/sdlc-records/governance/gov-enhancement-f88cfee6-9e3a-46f8-a88c-2412c0008d65/attempts/20261201T163031Z-d537f6c6-6d5c-4ebf-8daf-b1759e888664/report.md`, identity `20261201T163031Z-d537f6c6-6d5c-4ebf-8daf-b1759e888664-report-001`, SHA-256 `4630bbb3a095332fdcee626eeda641177c099be03b43899333ee5f7b6a122205`. Its observations are not newly adopted historical/source claims. Approval of this proposal adopts only the prospective checklist mappings that restate the existing rules. Any conflict is stopped for governed resolution.

Attempts/results contain `assessments`: exactly the common and stage-specific T IDs enumerated in `COMMON_RULES` / `STAGE_RULES` in the pinned helper. Each has `disposition` (`SATISFIED`, `NOT APPLICABLE`, `UNRESOLVED`), nonempty evidence-based `rationale`, and `evidence` reference list. SATISFIED must retain actual supporting evidence, whether inline qualification or integrity references. NOT APPLICABLE requires the specific route/subject reason, not removal of a control. Unresolved conditions block admission/success; they may be recorded truthfully on blocked/failed results. The helper independently recomputes feasible identity/hash/path/outcome/predecessor/count checks; it does not independently establish the checklist's semantic judgments.

This covers bootstrap/root/Work ID, fresh starts and qualification, both subject routes, exact approval/planned actors, all-bases-before-write/partial-state preservation, separate assurance, procedural manifests and operation/concurrency limits, complete Audit and Master/non-Master effectiveness, repeated/new findings and self-definition exceptions, conditional alarm/no automatic integration, non-circular terminal chain, immutable recovery/history and distinct optional Git gates. None is omitted merely because it needs actor judgment.

## Invocation and publication

From the canonical checkout, use:

```powershell
python .\scripts\governance_records.py --repository C:\path\to\<repository> --scope 'docs\sdlc-records\governance\<work-id>\attempts\<attempt-id>' --draft 'docs\sdlc-records\governance\<work-id>\attempts\<attempt-id>\attempt.partial'
```

Add `--publish` only for this actor's authorized JSON publication after validation. The draft must be in the destination directory and end `.partial`. Native final filenames are `attempt.json`, `evidence.json`, `result.json`, `checkpoint-NNN.json`, gate `request.json`, and decision `<record_identity>.json`; the decision identity follows the existing timestamp-plus-UUID convention. Gate scopes follow the existing human-gates layout.

Without `--publish`, exit 0 JSON reports structural checks only and `publication:null`. With publication, validate again, flush/fsync, same-directory Windows no-overwrite rename, exact readback, then emit the final path, identity and SHA-256. Exit 2 reports explicit JSON diagnostics on stderr for validation/IO failures, without rollback or a success-shaped fallback. CLI usage errors also return nonzero via argparse. Existing final files are immutable. If failure follows rename, inspect the actual final state; do not infer no effect or retry automatically.

The helper publishes structured JSON only. Canonical Markdown reports continue to use the existing authorized .partial/flush/no-overwrite/readback route. This is not a loophole to skip helper validation for their terminal result. Report identity presence in bound Markdown is a structural check only, not proof of content correctness. The helper has no source-writing, alarm, Git staging/commit/push, network, automatic actor, cleanup, rollback, migration or registry command.

## Validation and release boundary

After exact approved Application, run the focused stdlib tests only in an invocation explicitly authorizing bounded disposable fixture writes inside its own record scope. Set `SDLC_GOVERNANCE_TEST_ROOT` to an existing authorized fixture directory there; there is no silent host-temp fallback. `-B` prevents import bytecode writes to the evaluated source tree:

```powershell
$env:SDLC_GOVERNANCE_TEST_ROOT = '<authorized-own-attempt>\attachments\fixtures'
python -B -m unittest discover -s scripts\tests -p test_governance_records.py -v
```

Independent Verification must additionally exercise the positive/negative Q01-Q25 matrix in the investigation, with fresh disposable local fixture repositories, actual observed command/result shapes and source/no-overwrite assertions, without editing evaluated source or another actor's records. Unit tests alone are not all-stage acceptance. Include controlled publication collision, missing runtime, path/reparse cases, first-reservation/retry/historical-reference, native stage chains, actor tampering, partial failure, Audit/Remediation empty-findings chain and disclosed bypass cases. Do not declare the helper validated/effective until these checks and separate Review/complete Audit/adoption gates pass. No tests are claimed executed by a proposal.
