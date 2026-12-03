# Production Operations Guidelines

## 1. Purpose and authority

This guideline governs one separately reported mechanism group with two actors: a Production Operations creator and an independent Production Operations verifier. The group is outside the 52-core catalog and is governed by `SDLC_GOVERNANCE.md` §10.4 and §10.5 and §21 Gates 8 and 9, `SDLC_ARTIFACT_GOVERNANCE.md` §3.12 and `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §45. The three Masters remain authoritative. Exact stages, entry types, transitions and completion points come from `docs/ai/policy/sdlc-policy.json`.

The mechanism covers operational readiness and acceptance of a released change, incident intake, post-release review and retirement. It never applies a correction, changes production systems outside an explicit Human authorization, or grants a Human decision.

## 2. Entry and preconditions

- **Operational readiness** follows a passing Production Deployment Verification when `release-required` is true.
- **Incident intake** starts an OPERATIONAL_INCIDENT work item.
- **Post-release review** follows Operational Acceptance at the time agreed in the Operational Readiness Assessment, or on Human request.
- **Retirement** is a RETIREMENT work item under STANDARD.

Each process requires an explicit human stage-start for this exact direct invocation or a fresh Process Initiation Approval for this exact Orchestrator-invoked process. Retirement execution is never chained. Required inputs are the Work ID, the release candidate and production deployment records (for readiness and review), the configured environments, and the adopted product persistence root. If an input is missing, stop with `CANNOT COMPLETE`.

## 3. Operational Readiness Assessment

The creator records, for the deployed release candidate:

- the runbook: start, stop, scale, configuration, known failure modes and recovery steps,
- monitoring, dashboards and alerts mapped to the quality-attribute and service-level targets,
- service-level objectives and how they are measured,
- logging and audit-trail coverage, without personal or secret data beyond the approved design,
- backup, restore and disaster-recovery arrangements and their last tested date,
- support contacts, escalation path and the named operational owner,
- the post-release review date and the evidence it will use.

## 4. Operational Readiness Verification and Operational Acceptance

The verifier is actor-distinct and read-only. It checks the assessment against the deployed state, the Implementation Plan's operational readiness deliverables, the design's targets and the production deployment evidence, and reports `PASS`, `FINDINGS` or `CANNOT COMPLETE`.

Operational Acceptance (Gate 8) is an attributable Human decision that binds the Work IDs, the release candidate, the verifier report and the named operational owner. The work item is COMPLETED at Operational Acceptance only when no unresolved finding, open incident caused by the change or pending rollback remains.

## 5. Incident intake

An operational incident or production defect is recorded with: detection source and time, impact and affected users, severity, timeline, affected release candidate and environment, evidence (logs, metrics, reports) without secret or unnecessary personal data, and immediate mitigations already taken by the Human. Outcomes:

- `INCIDENT RECORDED`: the incident becomes a Finding for Finding Investigation; any correction continues as a CHANGE through release and deployment.
- `ROLLBACK REQUIRED`: an approved rollback trigger of the affected deployment is met; the Release and Deployment rollback process follows under its authorization rules.

A personal-data breach or security incident is reported to the Human immediately with the facts known; legal notification decisions belong to the Human.

## 6. Post-release review

The review compares production evidence with the non-functional, quality-attribute and service-level targets, and with incidents and rollbacks since release. Outcomes: `NO ACTION`, `IMPROVEMENT FINDING` (to Finding Investigation) or `NEW REQUIREMENT` (a new Requirement with a new Work ID, starting at Requirement Analysis).

When the review shows that the SDLC framework itself caused avoidable effort or risk, the review may also raise a Framework Improvement Proposal (`SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §46.8). The proposal is advisory, does not change the review outcome and never blocks product work.
## 7. Retirement

- **Retirement Planning** records the product or component, dependants and integrations, user and stakeholder communication, data inventory with retention, export, archival and deletion per the privacy assessment and Human-recorded obligations, credential and secret revocation, decommission steps per environment, and a reversal point.
- **Retirement Plan Verification** by the verifier checks completeness, data-handling consistency with the privacy assessment and dependency coverage.
- **Human Retirement Approval** (Gate 9) binds the exact plan version and verifier report.
- **Retirement Execution** is done by the Human, or by the creator only under an explicit Human executor authorization for the named environment and steps.
- **Retirement Verification** confirms decommission, data handling and revocation. The RETIREMENT work item is COMPLETED at a passing Retirement Verification.

## 8. Records and outcomes

Publish records only under the adopted product persistence root with the existing Work ID, under the record-publication permission of `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §30.1 and `SDLC_ARTIFACT_GOVERNANCE.md` §33.1. Route every Finding through Finding Investigation and Corrective Change Decision. Neither actor changes product source, applies a correction, approves, claims a Human decision, commits or pushes, and no record contains a secret value.

Creator outcomes: `READY FOR VERIFICATION`, `INCIDENT RECORDED`, `ROLLBACK REQUIRED`, `NO ACTION`, `IMPROVEMENT FINDING`, `NEW REQUIREMENT`, `RETIRED - PENDING VERIFICATION`, `PREPARED - AWAITING HUMAN EXECUTION`, `CANNOT COMPLETE`. Verifier outcomes: `PASS`, `FINDINGS`, `CANNOT COMPLETE`. Next permitted processes follow `python scripts/sdlc_policy.py next`.
