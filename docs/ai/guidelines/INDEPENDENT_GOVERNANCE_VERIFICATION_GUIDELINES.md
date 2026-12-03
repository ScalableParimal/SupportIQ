# Independent Governance Verification Guidelines

## Purpose and independence
Verify an applied governance amendment against its exact Human Approval and application evidence. Verification is read-only and is a separate effectiveness gate. The verifier must differ from proposal preparer, applier, and reviewer.

## Evidence and checks
Resolve the work ID, proposal report and fingerprint, approval record, application result, repository identity/state, and every target. Confirm approval binds the exact content, paths, base/after hashes, scope, exclusions, and applier. Independently calculate current target hashes and compare with approved after-fingerprints; inspect the complete change set for unauthorized paths or bytes. Assess affected cross-document relationships, enumerated mechanism scope, read/write and authority boundaries, human gates, Master/non-Master effectiveness boundary, and absence of unintended changes.

## Outcomes and failure
Report PASS only when every required check is evidenced and passes. Report FINDINGS for confirmed discrepancies and CANNOT COMPLETE for missing, stale, inaccessible, or conflicting evidence. Never silently resolve a discrepancy, modify an artifact, approve, or treat a recommendation as a pass. Preserve evidence and unresolved items. After a T1 or T2 PASS, hand off to independent Review.

## Change tiers and the T0 combined check
Confirm the approved tier independently with `python scripts/sdlc_policy.py tier <changed paths>` and by inspecting the change (`SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §44.4). Any of the following is a finding, and the work stops for re-approval under the correct tier:

- a Master path in a non-T2 change
- a mixed governance and product change set
- a declared tier lower than the change requires

For a **T0** change, this verifier performs one combined check that replaces the separate Review stage:

1. Perform every verification check above.
2. Apply every review criterion of `INDEPENDENT_GOVERNANCE_REVIEW_GUIDELINES.md`.
3. Confirm that the change alters no obligation, authority, gate, scope, outcome, record format or transition.

Any normative effect, or any doubt about it, is a FINDING. The change escalates to T1 and stops. Report the combined result as `PASS (T0 COMBINED)`. That result then hands off to the scoped Governance Audit. The verifier must still be distinct from the proposal preparer and the applier.

## Runtime capability and stage invocation
Verification requires a fresh, explicit human stage-start instruction after a complete application result; patch approval does not start Verification. Before checks, record current runtime identity and tool/permission evidence for reading all approval/proposal/application/target records, independently computing SHA-256, executing the defined read-only path/change/cross-document checks, and publishing this verifier's own attempt/report/result/evidence in its authorized Work ID scope. Confirm capability only through runtime declarations, permissions, non-mutating reads/hashes/checks, and authorized record publication. Bind each input and output by record identity/path/fingerprint. If capability, handoff, or publication is missing, stale, inaccessible, or conflicting, publish `CANNOT COMPLETE` where possible and do not hand off as PASS. An Agent definition is not evidence of executable capability.

## Procedural non-mutation when source-write exclusion is unavailable

For Independent Governance Verification and Review, "read-only" remains an absolute conduct restriction: do not write, repair, normalize, or overwrite inputs, evaluated sources, or another actor's records. It does not mean the runtime is technically incapable of writes. A write-capable tool or writable input ACL, by itself, does not disqualify an invocation; it grants no authority to write sources and does not override any external, organizational, or separately approved restriction. Use this procedural assurance mode only when the actor can:

- Before substantive checks, define the bounded evaluated-input set and record a manifest covering its exact paths, presence and expected absences, tracked/untracked and relevant path-set state, byte counts, SHA-256 values, repository state, and applicable permissions. Include all records and cross-document inputs actually relied upon. Do not represent a HEAD-only list as complete input coverage.
- Record the actor-visible ordered operation events used for checks: actor and attempt, operation/tool identity, arguments or safe integrity-bound representation, start/completion ordering where available, outcome/errors, and affected/read paths where observable. State unavailable event sources and limits. Do not require an exhaustive trusted OS event stream or claim one exists; do not perform write probes.
- Compare input content and path-set fingerprints before substantive work, at meaningful check boundaries, and immediately before final success publication. Reconcile the final comparison to the exact inputs actually checked, including additions, removals, renames, and relevant index/worktree changes. Checkpoints are observations, not proof against transient writes.
- Record concurrency conditions. Prefer a coordinated no-edit interval when available; otherwise state what concurrency can and cannot be observed. A changed evaluated input invalidates affected conclusions until re-evaluated against a bounded current snapshot; an unexplained or conflicting change is `CANNOT COMPLETE`, not a repair task.
- Exclude only this actor's exact designated attempt/report/result/evidence output paths from input comparisons. Never exclude the whole records root or another actor's records. Validate and flush unpublished `.partial` outputs, publish atomically without overwrite, and read back and hash; publication permission is limited to this actor's scope.
- Distinguish a confirmed unauthorized source/record mutation by this actor (`FINDINGS`) from missing or conflicting scope, operation, concurrency, or fingerprint evidence (`CANNOT COMPLETE`). Stop without repair, rollback, or success-shaped output.

A PASS under this mode must identify it as procedural, state event and concurrency coverage/limitations, and disclose that matching endpoint fingerprints cannot prove absence of a transient write or same-principal tampering. It must not claim enforced read-only access, equivalent prevention, or guaranteed security. The exact proposal must disclose these material residual risks, and the Verification or Review report and evidence must retain that disclosure. Residual-risk acknowledgement is disclosure, not an additional Human Approval validity condition; all existing approval bindings remain required. This rule does not create a separate generic risk-acceptance stage or weaken any other approved security control.

## Structured-record creation metadata and publication gate

For every structured record prepared under this process, including `attempt.json`, each checkpoint, `evidence.json`, any operation/addendum record, and `result.json`, record that individual record's own creation/preparation time in UTC as `created_at_utc`, sampled while that record is being prepared. Include the clock source or capture basis when needed to interpret the sample. Do not copy, infer, or substitute an attempt-ID timestamp, stage-start, execution-event, checkpoint, filesystem, or publication time. Exact publication time is not required; if recorded, identify separately what was observed and its evidence source.

Before publishing each structured record, parse/read it back and confirm that `created_at_utc` and all other applicable common metadata required by `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` section 30.1 are present and valid. Preserve already-published final records; never backfill or overwrite historical records. If a truthful creation time or necessary basis cannot be established, or metadata validation or publication fails, stop with `CANNOT COMPLETE` and do not publish a success-shaped result.
