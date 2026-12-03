# Release and Deployment Guidelines

## 1. Purpose and authority

This guideline governs one separately reported mechanism group with two actors: a Release and Deployment creator and an independent Release and Deployment verifier. The group is outside the 52-core catalog and is governed by `SDLC_GOVERNANCE.md` §10.1 to §10.3 and §21 Gates 6 and 7, `SDLC_ARTIFACT_GOVERNANCE.md` §3.11 and `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §45. The three Masters remain authoritative. Exact stages, conditions, transitions and deployment rules come from `docs/ai/policy/sdlc-policy.json`.

The mechanism takes accepted, committed work to a verified production deployment, and back by rollback when required. It never deploys, rolls back or changes an environment without the explicit Human authorization defined below.

## 2. Entry and preconditions

The stages run after Commit / Push when `release-required` is true. `release-required` is false only when the Human has explicitly recorded NO RELEASE NEEDED for the Work ID; then the work item is COMPLETED at Commit / Push and no stage of this group runs.

Each process requires an explicit human stage-start for this exact direct invocation or a fresh Process Initiation Approval for this exact Orchestrator-invoked process. `release-readiness` and `release-readiness-verification` may be chained under STREAMLINED or MINIMAL. Deployment, production deployment and rollback are never chained. Required inputs are the Work IDs, their Human Acceptance and commit identities, the approved Implementation Plan's release and rollback approach, the quality gate results from Implementation Verification, the environments from `docs/ai/config/sdlc-project.json` and the adopted product persistence root. If an input is missing, stop with `CANNOT COMPLETE`.

## 3. Release Readiness Assessment

The creator identifies one release candidate by exact commit and build or artifact identity and SHA-256, and records:

- the included Work IDs, each with Human Acceptance and commit,
- release notes for users and operators,
- the quality gate results and any unresolved finding with severity,
- the deployment plan per environment in promotion order, with the exact commands or pipeline, prerequisites, configuration and secret references (never secret values) and expected duration,
- data-migration steps, compatibility and reversibility,
- the rollback plan with measurable triggers, steps and data handling,
- the smoke, health and monitoring checks used to verify each deployment,
- the operational readiness deliverables to be confirmed by Production Operations.

A product without configured environments states its release target in the assessment.

## 4. Release Readiness Verification and Human Release Approval

The verifier is actor-distinct and read-only. It checks that the candidate identity matches the accepted commits, that every included Work ID is accepted, the quality gate evidence, the completeness and executability of the deployment and rollback plans, migration reversibility, that no secret value is recorded, and that unresolved findings are disclosed. It reports `PASS`, `FINDINGS` or `CANNOT COMPLETE`.

After a passing verification, the Human Release Approval (Gate 6) is an attributable decision that binds the Work IDs, the release candidate identity and SHA-256, and the verifier report. It approves that exact candidate only and does not authorize production deployment. A changed candidate requires a new assessment, verification and approval.

## 5. Executor authorization

The Human executes each deployment, or explicitly authorizes the creator to run the documented commands for one named environment and one release candidate. The authorization record names the environment, candidate, commands or pipeline, time window and executor. Without it the creator only prepares records and instructions. Credentials are used only through the configured secret store; no actor records, prints or commits a secret value.

## 6. Non-production deployment and verification

When `non-production-environment` is true, the approved candidate is deployed to each configured non-production environment in promotion order. The executor records the start, end, exact commands, output summary and deployed version. Deployment Verification, by the actor-distinct verifier, records the deployed version identity, smoke and health checks, acceptance checks and rollback-trigger evaluation, and reports `PASS`, `FINDINGS`, `ROLLBACK REQUIRED` or `CANNOT COMPLETE`.

## 7. Production Deployment Authorization and production deployment

Production deployment always requires Production Deployment Authorization (Gate 7): an attributable Human decision, given after Human Release Approval for the same candidate and after passing non-production verification when such an environment exists. It binds the candidate identity, the production environment, the executor, the time window and, unless the Human withholds it, the execution of the approved rollback plan. The production deployment then runs exactly as authorized; any deviation stops it. Production Deployment Verification follows with the same checks as section 6 plus production monitoring signals over the agreed observation period.

## 8. Rollback

A rollback runs when a verification reports `ROLLBACK REQUIRED`, an approved rollback trigger is met, or the Human orders it. Production Deployment Authorization covers executing the approved rollback plan for that deployment unless withheld; any other rollback needs a separate explicit Human authorization. The executor records the rollback; Rollback Verification by the verifier confirms the restored version, data state and health. Every rollback raises a Finding that follows Finding Investigation and Corrective Change Decision. A corrected candidate needs a new release cycle.

## 9. Records and outcomes

Publish records only under the adopted product persistence root with the existing Work IDs, under the record-publication permission of `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §30.1 and `SDLC_ARTIFACT_GOVERNANCE.md` §33.1. Neither actor changes product source, approves, claims a Human decision, commits or pushes.

Creator outcomes: `READY FOR VERIFICATION`, `DEPLOYED - PENDING VERIFICATION`, `ROLLED BACK - PENDING VERIFICATION`, `PREPARED - AWAITING HUMAN EXECUTION`, `CANNOT COMPLETE`. Verifier outcomes: `PASS`, `FINDINGS`, `ROLLBACK REQUIRED`, `CANNOT COMPLETE`. Next permitted processes follow `python scripts/sdlc_policy.py next`.
