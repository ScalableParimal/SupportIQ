# SDLC Governance

## 1. Purpose

This document defines the governed AI-assisted Software Development Life Cycle (SDLC) used by this repository.

It establishes:

- the overall development lifecycle,
- the relationship between requirements, analysis, architecture and security design, planning, implementation, verification, review, acceptance, release, deployment, production operation and retirement,
- the human approval gates,
- the role of AI at each stage,
- the controlled process for handling findings and corrective changes,
- the required sequencing between governed activities,
- the relationship between SDLC lifecycle stages and their governed execution mechanisms.

This document defines the overall lifecycle and governance relationships only.

Detailed normative rules for individual activities are defined by the applicable guideline documents under:

`docs/ai/guidelines/`

Reusable AI execution procedures are defined by the applicable Skills under:

`.github/skills/`

Controlled AI execution entry points are defined by the applicable SDLC Process Agents under:

`.github/agents/`

The Skills and Agents must operate within the authority established by this document and the other master governance documents. They must not redefine lifecycle authority, human approval authority, or governed artifact authority.

---

## 2. Governance Principles

The SDLC follows these principles:

1. The approved Requirement is the business source of truth.
2. The approved Implementation Plan is the implementation source of truth.
3. The actual repository is the technical source of truth for existing implementation.
4. AI may analyse, verify, plan, implement, investigate, and review within the applicable governed process.
5. AI must not claim Human Approval or Human Acceptance.
6. Human decisions and approvals are explicit governance gates.
7. Verification is independent of the activity being verified.
8. Findings must follow the governed Finding Investigation and Corrective Change process.
9. Corrective implementation must always use the current approved Implementation Plan.
10. A task ID, recently changed file, or reported finding must not unnecessarily restrict a complete verification or review.
11. A downstream activity must use the current approved output of the applicable upstream stage.
12. When a governed artifact changes, the applicable downstream verification and approval process must be reconsidered.
13. SDLC Process Skills define reusable AI execution procedures and must not redefine governance authority.
14. SDLC Process Agents provide controlled execution boundaries and must not bypass Skills, governed processes, or human approval and acceptance gates.
15. Skills and Agents are execution mechanisms for the governed lifecycle; they are not additional lifecycle stages or human authority.
16. Implementation work that may overlap across tasks or features is governed by mandatory concurrency controls. Relevant task/feature dependencies, shared change surfaces, and repository/checkout/worktree context must be assessed; an absent dependency declaration does not establish independence or concurrency safety. If relevant information or safety is unknown or unassessed, the affected work must be sequenced or serialized until assessed. Implementation writes in one shared checkout must be serialized and coordinated by one Orchestrator; no second write may be dispatched there while a write is active or exclusive coordination cannot be established. Concurrent implementation writes may proceed only in isolated worktrees and require an explicit integration/reconciliation step before the work is combined and verified. Read-only analysis/planning may overlap only where existing process boundaries and distinct output scopes permit. Applicable Planning, Plan Verification, Implementation, and Orchestrator artifacts define the detailed execution of these controls. This principle does not authorize a lock, reservation, scheduler, persistence/state mechanism, new Skill, Agent, or core artifact.

---

## 3. Governed SDLC Lifecycle

### Fresh-repository governance initialization

A repository that has not yet established its governance persistence root or prospective Master baseline must not be required to produce historical governance records that cannot yet exist. Before the first governance-process invocation, follow the one-time first-use route in `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §30.1 and the publication boundary in `SDLC_ARTIFACT_GOVERNANCE.md` §33.1. The default lightweight evidence route for a GitHub-hosted repository is an attributable authorization comment or review in the canonical repository, validated against the exact repository commit, Master fingerprints, record root, Work ID, actor, and limited initial stage.

The bootstrap authorization permits only the first actor-owned invocation publication and the explicitly authorized complete Governance Audit. It does not authorize remediation or source changes, waive ordinary audit criteria, adopt a product persistence root, or adopt a Master baseline. Findings proceed through the normal governed investigation, decision, approval, application, independent verification, review, and re-audit lifecycle. A separate explicit Human decision must adopt the product persistence root before any product-process record or Portability Assessment. Inherited Master files remain candidate text until the target-repository audit and required assurance pass and a separate Human decision adopts the exact three-file baseline. Governance-root bootstrap/Audit is not product-root or baseline adoption. An interrupted or established repository must be reconciled against its existing records; it must not be declared fresh to bypass missing evidence.


### Portability Assessment entry and reassessment

Before a new target project begins its first SDLC activity under this framework, the Portability Assessment mechanism defined in `SDLC_ARTIFACT_GOVERNANCE.md` §3.4 must complete an assessment against identified source-framework and target-project baselines. The assessment is advisory: it reports evidence, classifications, adaptations, uncertainties, and any recommended possible blocking condition. A human authorized for that project must explicitly decide whether each recommended possible blocking condition applies to that project. The Assessment Agent must neither make that decision nor automatically enforce a block. Record the human decision and rationale with assessment evidence; do not label it Human Requirement Approval or Human Acceptance. Until the human decision about a recommended possible blocker is recorded, the first SDLC activity (or, on reassessment, the next affected SDLC activity) does not start. This decision does not approve a product Requirement or Implementation Plan.

Reassess on an explicit human request and after a material change that can affect prior assessment applicability. Material changes include applicable Master/Governance Assessment artifacts or invocation/approval/traceability rules; target-project requirements or scope; architecture, technology stack, repositories/workspace boundaries or project instructions changed outside Project Instructions Setup; integrations, security/access controls, CI/test/deployment/operational context; or other declared assessment inputs. A write governed by Project Instructions Setup is not itself a material change; it triggers reassessment only when it reflects a change to another listed dimension (for example, the stack, architecture, or repository boundaries). The assessment Guideline defines evidence-based reuse and affected-dimension reassessment. Record changed source/target identity and fingerprints; do not reuse a prior conclusion where its scope, inputs, or applicability changed. Do not create unconditional repeated execution or automatic Agent invocation.

On explicit or material-change reassessment, the next affected SDLC activity includes a directly invoked product-subject core process only when the assessment's stated possible-blocker scope includes that process/stage, a governed artifact it uses or changes, or a required downstream action it performs. A blocker expressly scoped to the whole target affects all subsequent product-subject core stages. Before starting an affected stage, its actor must resolve the applicable assessment and record an attributable Human decision on every in-scope recommended possible blocker; follow any explicit conditions or hold direction. If the assessment, blocker scope, decision, or its effect on the stage is missing, stale, unresolvable, or ambiguous, do not start and request evidence or Human clarification. The actor must not make or infer the Human decision or invoke Portability Assessment automatically. If no applicable reassessment or no in-scope blocker exists, record that determination and its basis. Governance-only work is excluded; the first-activity and separately governed Setup gates remain unchanged.

This entry control is part of the existing lifecycle, not a parallel lifecycle. Ordinary lifecycle stages and approval authorities remain unchanged.

### Repository Baseline Setup entry and refresh

The separately reported Repository Baseline Setup mechanism in
`SDLC_ARTIFACT_GOVERNANCE.md` §3.7 identifies project-specific baseline needs
and applies only individually human-approved baseline files. Phase 1 follows
Portability Assessment and its recorded blocker dispositions and precedes
Project Instructions Setup Phase 1 and the first Requirement Analysis. Phase 2
follows the first Human Plan Approval and precedes Project Instructions Setup
Phase 2 and the first Implementation. Refresh applies when relevant inputs
change. The Guideline defines per-item applicability, requiredness, independent
approval, scoped waiver, phase satisfaction, safe application and evidence.

An unresolved classification is not optional and blocks the affected phase;
the human must first classify it before any named required-item waiver. An
optional deferred item does not alone block. A missing required item blocks
unless satisfied by an applicable recorded waiver. No Agent is automatically
invoked. For existing onboarded projects these checks apply prospectively at the
next affected process start after effectiveness and applicable Master-baseline
adoption, without invalidating past approvals or interrupting an active stage.
Directly invoked affected product processes enforce the same applicable
transition and refresh checks; governance-only work is excluded. Do not require
Phase 2 before first Human Plan Approval or merely to create or verify a
candidate Plan. The Guideline defines the narrowly scoped non-circular
investigation and decision route for an unmet baseline gate.

### Project Instructions Setup entry and refresh

Every target project must have a current, human-approved `.github/copilot-instructions.md` before governed work depends on it. The Project Instructions Setup mechanism, defined in `SDLC_ARTIFACT_GOVERNANCE.md` §3.6, generates the file through an interactive, evidence-prefilled questionnaire. The authorized human answers the questionnaire and approves the exact content, so no ad-hoc prompt is needed.

- **Phase 1 (baseline):** runs after the Portability Assessment and its recorded blocker dispositions, and before the first Requirement Analysis.
- **Phase 2 (engineering finalization):** runs after the first Human Plan Approval and before the first Implementation.
- **Refresh:** runs on the triggers in the Setup Guideline.

The Setup Agent writes only that file plus its own records under the adopted product root, and it writes the file only after an explicit, attributable Human Instructions Approval of the exact content and its SHA-256. That approval is distinct from Human Requirement Approval, Human Review Approval, Human Plan Approval, Human Acceptance, and Process Initiation Approval.

A phase is satisfied only by a recorded `INSTRUCTIONS APPLIED` result or a recorded, scoped human waiver as defined in `SDLC_ARTIFACT_GOVERNANCE.md` §3.6. Until the applicable phase is satisfied, the dependent stage (Requirement Analysis for Phase 1, Implementation for Phase 2) does not start.

The approved instructions rank below the Masters, the approved Requirement, and the approved Plan. The exception is the designated mandatory team rules, which a Plan may tighten but not weaken. The instructions create no approval authority. The file changes only through Project Instructions Setup and is committed only through the separate, instructions-only commit route in `SDLC_ARTIFACT_GOVERNANCE.md` §3.6. It is never part of a feature change set.

The onboarding and lifecycle order is:

    Framework installation (manifest-verified) and project configuration
            ↓
    Governance-root bootstrap and complete Governance Audit
            ↓
    Product-root adoption and Master-baseline adoption
            ↓
    Portability Assessment and recorded blocker dispositions
            ↓
    Repository Baseline Setup — Phase 1
            ↓
    Project Instructions Setup — Phase 1 (baseline)

**Unified Repository Onboarding entry.** The separately reported Repository Onboarding mechanism (`SDLC_ARTIFACT_GOVERNANCE.md` §3.9) is the single human-invoked entry point for this order. It discovers repository capabilities, assesses each onboarding gate, produces one consolidated report, and prepares the next stage. It may invoke the current stage's Agent only after a fresh, explicit, attributable Human stage-start for that exact stage, one stage at a time. It does not replace, reorder, or satisfy any stage, decision, or precondition above, and every stage actor keeps its own preconditions. Using it is optional; invoking each stage directly remains valid.

The standard lifecycle is:

    Source Requirement
            ↓
    Requirement Analysis
            ↓
    Requirement Analysis Verification
            ↓
    Resolve Verification Findings / Decisions
            ↓
    Human Requirement Approval
            ↓
    Architecture and Security Design (when asd-required; section 4.5)
            ↓
    Architecture and Security Design Verification (when asd-required)
            ↓
    Human Architecture Decision Approval (when architecture-decision-required; Gate 5)
            ↓
    Optional UI Prototyping (recorded skip or approved optional prototype; never a Planning prerequisite)
            ↓
    Implementation Planning
            ↓
    Implementation Plan Verification
            ↓
    Resolve Plan Verification Findings / Decisions
            ↓
    Human Review Package
            ↓
    Human Review Approval
            ↓
    Human Plan Approval
            ↓
    Repository Baseline Setup — Phase 2 (first Implementation; refresh when triggered)
            ↓
    Project Instructions Setup — Phase 2 (first Implementation; refresh when triggered)
            ↓
    Implementation
            ↓
    Implementation Self-Check
            ↓
    Implementation Verification
            ↓
    Implementation Review
            ↓
    Human Acceptance
            ↓
    Commit / Push   (COMPLETED here only when the Human records NO RELEASE NEEDED)
            ↓
    Release Readiness Assessment
            ↓
    Release Readiness Verification
            ↓
    Human Release Approval (Gate 6)
            ↓
    Non-Production Deployment and Verification (when a non-production environment is configured)
            ↓
    Production Deployment Authorization (Gate 7)
            ↓
    Production Deployment
            ↓
    Production Deployment Verification (rollback when required; section 10.3)
            ↓
    Operational Readiness Assessment
            ↓
    Operational Readiness Verification
            ↓
    Operational Acceptance (Gate 8)   (COMPLETED)

Production operation continues after Operational Acceptance through incident intake, post-release review and, when the product or a component is withdrawn, the Retirement path (section 10.5).

Each stage must use the current approved output of the applicable upstream stage.

**Stage-based entry.** Every work item enters the lifecycle at the stage that matches its current state. The entry types NEW_PRODUCT, CHANGE, OPERATIONAL_INCIDENT and RETIREMENT, their allowed profiles and their stage sequences are defined in `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §45 and `docs/ai/policy/sdlc-policy.json`. `python scripts/sdlc_policy.py entry` reports the remaining, conditional and skipped stages for a work item. Conditional stages (asd-required, architecture-decision-required, release-required, non-production-environment) are skipped only when their recorded condition is false.

**Execution profiles.** Every product work item runs under one Human-confirmed execution profile defined by `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §44 and `docs/ai/policy/sdlc-policy.json`:

- **STANDARD** is the default and is the lifecycle above.
- **STREAMLINED** keeps every stage and gate above. It may use lighter short-form artifacts, chained stage-starts between Human gates, and a single message that states both Review and Plan Approval.
- **MINIMAL** starts at Implementation Planning. It applies only to a documentation-only or test-only change that traces to a current approved Requirement.

No profile removes a Human gate, a verification, a review, the release and operations stages, or the corrective path. Escalation to a more rigorous profile is automatic. Downgrade requires a Human decision.

---

## 4. Requirement Stage

### 4.1 Source Requirement

The Requirement defines the business need, expected behavior, scope, constraints, and acceptance expectations.

The Requirement is the authoritative business source of truth.

AI must not silently redefine the Requirement.

### 4.2 Requirement Analysis

Requirement Analysis is performed by AI using the Requirement as its source of truth.

The analysis identifies:

- missing information,
- ambiguities,
- conflicts,
- assumptions,
- business rules,
- scope boundaries,
- dependencies,
- relevant technical impact,
- non-functional requirements (performance, availability, scalability, accessibility, compatibility, maintainability) with measurable targets,
- operational requirements (monitoring, logging, support, backup and recovery, data retention),
- the release intent (release-required or a proposed NO RELEASE NEEDED for Human decision),
- the mandatory Security and Privacy Screening,
- decisions requiring human input.

**Security and Privacy Screening (mandatory).** Every product change records one screening result:

- **NONE**: no security- or privacy-relevant element is touched; a one-line reason is recorded.
- **LIGHT**: security- or privacy-relevant but within existing approved controls; the controls and how Implementation Verification will check them are listed.
- **FULL**: requires the Architecture and Security Design stage (section 4.5).

The result is FULL when the change introduces or changes authentication, authorization, session or identity handling; processing of personal, regulated or sensitive data (including new purposes, recipients or retention); external exposure; secrets, cryptography or key management; or a component, trust boundary or deployment topology; or when the Human requests FULL. In doubt, choose FULL. A MINIMAL change records the screening in its Implementation Plan. Requirement Analysis Verification verifies the screening.

Requirement Analysis does not approve the Requirement.

Requirement Analysis does not create an implementation plan.

### 4.3 Requirement Analysis Verification

Requirement Analysis Verification independently verifies the complete current Requirement Analysis and resulting updated Requirement against the source Requirement and applicable decisions.

Verification must consider the complete current artifact, not only recently changed sections.

AI verification does not constitute Human Requirement Approval.

### 4.4 Human Requirement Approval

Human Requirement Approval is the formal business approval gate.

The Requirement must not proceed to implementation planning as an approved Requirement until the required verification findings and decisions have been resolved and the human approval has been obtained.

### 4.5 Architecture and Security Design

Architecture and Security Design (ASD) runs after Human Requirement Approval when asd-required is true: a new product, a change to the architecture or a trust boundary, or a screening result of FULL. It is performed by the separately reported Architecture and Security Design mechanism (`SDLC_ARTIFACT_GOVERNANCE.md` §3.10) and produces, against the current approved Requirement:

- the architecture baseline or its change (components, interfaces, data flows, deployment topology),
- Architecture Decision Records (ADRs), each with context, options, decision and consequences,
- a threat model of the affected trust boundaries, threats, mitigations and residual risks,
- a privacy impact assessment of personal data, purposes, legal basis as recorded by the Human, retention, recipients and data-subject rights,
- quality-attribute targets that Implementation Planning must honour.

ASD Verification independently verifies the complete design. Human Architecture Decision Approval (Gate 5) is required when the design changes the architecture baseline, records a new or superseding ADR, or leaves a security or privacy risk that needs Human acceptance. ASD does not redefine the Requirement; a needed Requirement change follows section 12. Implementation Planning, Plan Verification, Implementation Verification and Implementation Review use the current verified and, when required, approved design as an upstream source.

---

## 5. Implementation Planning Stage

### 5.1 Implementation Planning

Implementation Planning creates the Implementation Plan from:

- the current approved Requirement,
- the current verified and, when required, approved Architecture and Security Design,
- applicable architecture,
- engineering guidelines,
- repository constraints,
- relevant technical evidence.

The Implementation Plan must also define the quality engineering approach:

- a **test strategy** mapping every acceptance criterion and non-functional target to unit, integration, end-to-end, performance, accessibility or security tests, with test data and environments,
- **quality gate criteria** that Implementation Verification applies (build, all tests, coverage or risk-based equivalent, static analysis, dependency and secret scanning where configured, threat-model mitigations for a FULL screening),
- the **release and deployment approach**, including rollback strategy, data-migration reversibility and feature flags, or the proposed NO RELEASE NEEDED,
- **operational readiness** deliverables: monitoring, alerts, logs, runbook updates and the operational owner.

The Implementation Plan must not redefine the business Requirement.

### 5.2 Implementation Plan Verification

Implementation Plan Verification independently verifies the complete current Implementation Plan against:

- the current approved Requirement,
- applicable architecture,
- engineering guidelines,
- repository constraints,
- technical feasibility,
- testing and acceptance needs,
- completeness of the test strategy, quality gate criteria, release and rollback approach and operational readiness deliverables.

The verification must cover the complete current plan.

Task IDs and recently changed tasks are context only and must not restrict complete plan verification.

AI verification does not constitute Human Plan Approval.

### 5.3 Human Review Approval

Human Review Approval is a required manual human gate that occurs after complete Implementation Plan Verification and resolution of all required verification findings and decisions.

Human Review Approval authorizes only progression to separate Human Plan Approval.

It does not approve the plan, authorize implementation, waive unresolved required findings, or replace any Human Approval required before applying a corrective change.

### 5.4 Human Plan Approval

Human Plan Approval is the formal approval gate for the Implementation Plan.

Implementation must use the current approved Implementation Plan.

Implementation must not proceed against an unapproved or superseded plan.

---

## 6. Implementation Stage

### 6.1 Implementation

Implementation is performed against:

- the current approved Requirement,
- the current approved Implementation Plan,
- the actual repository.

Implementation must remain within the approved scope.

If a material conflict or deviation is discovered, implementation must stop at the affected point and follow the governed finding/corrective-change process, except that an eligible optional-security-test finding under section 11.1 is handled without blocking technical progression. This exception does not authorize applying a correction outside the governed process.

### 6.2 Implementation Self-Check

The Implementation Self-Check is performed after implementation.

It may include:

- build validation,
- automated tests,
- architecture checks,
- traceability checks,
- repository consistency checks,
- diff inspection,
- implementation-specific validation.

Implementation Self-Check is an implementation activity.

It does not replace formal Implementation Verification.

It does not constitute Human Acceptance.

---

## 7. Implementation Verification

Implementation Verification independently verifies the complete current implementation against:

- the current approved Requirement,
- the current approved Implementation Plan,
- applicable architecture,
- engineering guidelines,
- repository constraints,
- available evidence.

Verification must cover the complete current implementation.

Implementation Verification applies the quality gate criteria of the current approved Implementation Plan and records each criterion's result with evidence. For a LIGHT screening it checks the listed controls; for a FULL screening it checks every threat-model mitigation and privacy control of the current Architecture and Security Design. An unmet criterion is a finding.

Task IDs, recently changed files, findings, and corrective changes are context only and must not unnecessarily restrict verification scope.

Implementation Verification is read-only.

Implementation Verification does not perform corrections.

Implementation Verification does not constitute Human Acceptance.

---

## 8. Implementation Review

Implementation Review evaluates the complete current implementation from a broader engineering and quality perspective.

The review may cover:

- architecture,
- design quality,
- code quality,
- error handling,
- validation,
- data integrity,
- security,
- performance,
- testing,
- configuration,
- operational concerns,
- repository consistency.

Implementation Review does not directly apply corrections.

Material findings follow the governed finding and corrective-change process.

Implementation Review does not constitute Human Acceptance.

---

## 9. Human Acceptance

Human Acceptance is the final human gate before the implementation is considered accepted.

Human Acceptance occurs after the applicable:

- Implementation Verification,
- Implementation Review,
- resolution of other required findings and corrective work; eligible unresolved security-test findings may be presented under section 11.1,
- corrective implementation,
- re-verification,
- re-review

have been completed.

AI must not claim Human Acceptance.

---

## 10. Commit and Push

Commit and Push occur only after the required Human Acceptance gate has been satisfied. The separate exceptions are the instructions-only commit of `.github/copilot-instructions.md` in `SDLC_ARTIFACT_GOVERNANCE.md` §3.6 and the baseline-only commit in §3.7. Each requires its specified result, exact fingerprint checks and separate explicit commit authorization, and neither contains product implementation. Neither exception authorizes a push.

The committed implementation must correspond to the accepted implementation state.

### 10.1 Release decision

After Commit / Push the work item continues to release unless the Human has explicitly recorded NO RELEASE NEEDED for the Work ID (for example documentation-only or tooling-only work). Only the Human records NO RELEASE NEEDED; then the work item is COMPLETED at Commit / Push. Otherwise release-required is true.

### 10.2 Release Readiness and Human Release Approval

The separately reported Release and Deployment mechanism (`SDLC_ARTIFACT_GOVERNANCE.md` §3.11) prepares a Release Readiness Assessment for one release candidate (an exact commit and build or artifact identity) containing: the included Work IDs and their Human Acceptance, release notes, the quality gate results, unresolved findings with severity, the deployment plan per environment, the rollback plan with its triggers, data-migration and compatibility notes, and the operational readiness deliverables. Release Readiness Verification independently verifies it. Human Release Approval (Gate 6) approves that exact release candidate only; a changed candidate needs a new assessment, verification and approval.

### 10.3 Deployment and Rollback

Environments come from `docs/ai/config/sdlc-project.json` `environments`: a list in promotion order, each entry with a unique `name` and a `kind` of `production` or `non-production`. A product without configured environments states its release target in the Release Readiness Assessment.

- **Executor.** The Human executes the deployment, or explicitly authorizes the Release and Deployment actor to run the documented commands for one named environment and one release candidate. No actor deploys without that authorization.
- **Non-production.** When a non-production environment is configured, the approved candidate is deployed there first and Deployment Verification records smoke, health and acceptance checks before production authorization is requested.
- **Production.** Production deployment always requires Production Deployment Authorization (Gate 7), given after Human Release Approval for the same candidate. It is never chained.
- **Verification.** Production Deployment Verification records deployed version identity, smoke and health checks, monitoring signals and the rollback-trigger evaluation.
- **Rollback.** The approved rollback plan names its triggers. Production Deployment Authorization also authorizes executing that rollback plan for that deployment unless the Human withholds it; any other rollback needs a separate explicit Human authorization. Every rollback is verified and raises a Finding that follows section 11.
- **Secrets.** No actor records secret values; records name only the configured secret store reference.

### 10.4 Operational Readiness and Operational Acceptance

The separately reported Production Operations mechanism (`SDLC_ARTIFACT_GOVERNANCE.md` §3.12) prepares an Operational Readiness Assessment: the runbook, monitoring and alerts, service-level objectives, logging, backup and recovery, support contacts and the named operational owner. Operational Readiness Verification independently verifies it against the deployed state. Operational Acceptance (Gate 8) is the Human acceptance of the released change into production operation. The work item is COMPLETED at Operational Acceptance, provided no unresolved finding, open incident caused by the change or pending rollback remains.

### 10.5 Production Operations and Retirement

- **Incident intake.** An operational incident or production defect enters as an OPERATIONAL_INCIDENT work item. Incident Intake records impact, severity, timeline, affected version and evidence, and either raises a Finding (section 11) or, when an approved rollback trigger is met, routes to rollback. A correction then continues as a CHANGE through release and deployment.
- **Post-release review.** A post-release review compares production behaviour with the non-functional and operational targets. An improvement raises a Finding; a new need starts a new Requirement with a new Work ID.
- **Retirement.** Withdrawing a product or component is a RETIREMENT work item under STANDARD: Retirement Planning (data retention, export and deletion, dependants, communication, decommission steps), independent Retirement Plan Verification, Human Retirement Approval (Gate 9), Retirement Execution (by the Human or an explicitly authorized actor; never chained) and Retirement Verification.

---

## 11. Finding and Corrective Change Lifecycle

Findings may originate from:

- Requirement Analysis Verification,
- Implementation Plan Verification,
- Implementation Verification,
- Implementation Review,
- testing,
- Architecture and Security Design Verification, Release Readiness Verification, deployment and production deployment verification, rollback, Operational Readiness Verification and Retirement verification,
- operational incidents and post-release reviews,
- other governed engineering activities.

The standard corrective path is:

    Finding
       ↓
    Finding Investigation
       ↓
    Corrective Change Decision & Plan Update
       ↓
    Required Human Approval
       ↓
    Apply Approved Change
       ↓
    Required Verification
       ↓
    Required Review
       ↓
    Human Acceptance where applicable

A finding must not be corrected informally outside the applicable governed process when the correction materially affects a governed artifact.

Finding Investigation records a triage tier of TRIVIAL, STANDARD or COMPLEX under `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §44.5.

- A TRIVIAL finding may use a short-form report.
- Every tier still proceeds to Corrective Change Decision.
- Triage never shortens the corrective path above.

### 11.1 Optional Security Vulnerability Testing and Findings

The Security and Privacy Screening (section 4.2), the Architecture and Security Design for a FULL screening (section 4.5) and the quality gate criteria (section 7) are mandatory. This section concerns only additional security-vulnerability testing beyond those controls.

Security-vulnerability testing is optional by default. This framework does not require security-test execution, a scanner, or a test result unless an applicable approved Requirement expressly requires it. Omitting an optional test or result is not, by itself, a verification gap or progression blocker. Testing must stay within explicitly authorized targets and scope; production or third-party testing requires explicit authorization.

An eligible security-test finding is an issue directly identified by an optional security-vulnerability test. Record the test scope, target and revision, method/tool and configuration where available, result, limitations, and each finding's evidence and severity. Route every finding, of every severity, through the existing Finding Investigation and Corrective Change Decision processes. Do not omit, downgrade, close, or waive a finding under this exception.

Eligible findings may be investigated and handled in parallel with technical work. An eligible finding by itself does not block Implementation, Implementation Verification, Implementation Review, or handoff for Human Acceptance consideration. Existing process-initiation requirements apply to each process. At Human Acceptance, present every unresolved eligible finding, its severity, evidence, current Finding Process status, and material risk. Only the Human decides whether to accept or withhold acceptance; no AI actor may treat this exception as acceptance or risk approval.

This exception does not change Human Requirement Approval, Human Review Approval, Human Plan Approval, explicit requirements in an approved Requirement, non-security findings, corrective-change approval or implementation controls, or Commit/Push rules. Unresolved eligible findings continue to prevent the Orchestrator from reporting the lifecycle as COMPLETED until resolved under the existing Finding Process.

---

## 12. Requirement Change Path

If a finding requires a Requirement change:

    Finding
       ↓
    Finding Investigation
       ↓
    Corrective Change Decision
       ↓
    Requirement Update
       ↓
    Requirement Analysis
       ↓
    Complete Requirement Analysis Verification
       ↓
    Resolve Findings / Decisions
       ↓
    Human Requirement Approval
       ↓
    Optional UI Prototyping (recorded skip or approved optional prototype; never a Planning prerequisite)
       ↓
    Plan Evaluation
       ↓
    Implementation Planning / Plan Update as Required
       ↓
    Implementation Plan Verification as Required
       ↓
    Resolve Findings / Decisions as Required
       ↓
    Human Review Approval
       ↓
    Human Plan Approval
       ↓
    Implementation

A Requirement change must not be introduced directly through implementation.

### Human-Requested Requirement Amendment (Non-Finding)

A human-requested product Requirement amendment that is not caused by a Finding is a separate route and must not be classified as or routed through the Finding-led path. Follow the request, decision-authority, affected-work hold, impact, and re-entry requirements in SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md section 8. An accepted request uses the existing Requirement Update path and required downstream approval gates. It does not authorize implementation against an unapproved Requirement or bypass complete-scope Requirement Analysis Verification, Human Requirement Approval, Plan Impact Evaluation, or required plan gates. No new stage, agent, or approval gate is added to this route.

---

## 13. Implementation Plan Change Path

If a finding requires an Implementation Plan change:

    Finding
       ↓
    Finding Investigation
       ↓
    Corrective Change Decision
       ↓
    Proposed Plan Update
       ↓
    Required Human Approval
       ↓
    Apply Approved Plan Update
       ↓
    Complete Implementation Plan Verification
       ↓
    Resolve Findings / Decisions
       ↓
    Human Review Approval
       ↓
    Human Plan Approval
       ↓
    Implementation

Implementation must always use the current approved Implementation Plan.

---

## 14. Implementation Finding Path

If Implementation Verification or Implementation Review identifies a material implementation finding:

    Implementation Finding
            ↓
    Finding Investigation
            ↓
    Corrective Change Decision & Plan Update
            ↓
    Human Approval where required
            ↓
    Update Requirement / Plan where required
            ↓
    Implement Corrective Change
            ↓
    Complete Implementation Verification
            ↓
    Implementation Review
            ↓
    Human Acceptance

The corrective implementation must not bypass the applicable approval or verification gates.

---

## 15. No Direct Corrective Implementation from a Finding

The following shortcut is not permitted:

    Finding
       ↓
    Direct Code Change

The governed path must be used:

    Finding
       ↓
    Investigation
       ↓
    Corrective Decision
       ↓
    Required Approval
       ↓
    Implementation
       ↓
    Verification
       ↓
    Review

---

## 16. Current Approved Artifact Principle

At every downstream stage, use the latest approved version of the applicable upstream artifact.

Examples:

    Source / Updated Requirement
            ↓
    Requirement Analysis

    Current Approved Requirement
            ↓
    Implementation Planning

    Current Approved Requirement
            +
    Current Approved Implementation Plan
            ↓
    Implementation

If an upstream artifact changes, downstream artifacts must be evaluated for impact.

No downstream process may continue using a superseded artifact as though it were current.

---

## 17. Verification and Approval Separation

The following distinctions are mandatory:

| Activity | Meaning |
|---|---|
| Requirement Analysis | AI analysis of the requirement |
| Requirement Analysis Verification | Independent AI verification |
| Human Requirement Approval | Human business approval |
| Human Prototype Approval | Human decision permitting use of one exact independently verified optional prototype; not Requirement, Plan, implementation, or acceptance approval |
| Implementation Planning | AI creation of implementation plan |
| Implementation Plan Verification | Independent AI verification |
| Human Review Approval | Required manual human gate authorizing only progression to Human Plan Approval; not plan approval or implementation authority |
| Human Plan Approval | Human approval of implementation plan |
| Implementation Self-Check | AI implementation-level validation |
| Implementation Verification | Independent AI verification of complete implementation |
| Implementation Review | Independent engineering/quality review |
| Human Acceptance | Human acceptance of implementation |

AI must not treat one activity as another.

---

## 18. AI Authority Boundary

AI may:

- analyse,
- identify issues,
- ask questions,
- recommend decisions,
- create plans,
- implement approved work,
- verify,
- investigate findings,
- recommend corrective actions,
- review implementations.

AI must not:

- silently change an approved Requirement,
- silently change an approved Implementation Plan,
- make an unresolved human business decision,
- claim Human Requirement Approval,
- claim Human Plan Approval,
- claim Human Acceptance,
- claim Human Architecture Decision Approval, Human Release Approval, Production Deployment Authorization, Operational Acceptance or Human Retirement Approval,
- deploy, roll back or retire anything without the explicit Human authorization required by section 10,
- bypass required verification,
- bypass required corrective-change governance.

---

## 19. Scope Principle

A request may identify:

- task IDs,
- changed files,
- components,
- findings,
- implementation slices,
- specific verification objectives.

These are execution context unless the applicable governed process explicitly defines them as the complete scope.

For complete verification and review activities:

> Task IDs and recently changed artifacts are context, not a substitute for complete-scope verification or review.

---

## 20. Read-Only Governance Activities

The following activities must not directly modify governed artifacts:

- Requirement Analysis Verification
- Implementation Plan Verification
- Implementation Verification
- Implementation Review
- Finding Investigation
- Corrective Change Decision & Plan Update

These activities may recommend changes and route findings, but the applicable governed change process must be used to apply them.

---

## 21. Standard Human Approval Gates

The standard human gates are:

### Gate 1 — Human Requirement Approval

Occurs after:

    Requirement
    → Requirement Analysis
    → Requirement Analysis Verification
    → Finding / Decision Resolution

### Gate 2 — Human Review Approval

Occurs after:

    Approved Requirement
    → Implementation Planning
    → Implementation Plan Verification
    → Finding / Decision Resolution
    → Human Review Package

Authorizes only progression to Human Plan Approval.

### Gate 3 — Human Plan Approval

Occurs after:

    Approved Requirement
    → Implementation Planning
    → Implementation Plan Verification
    → Finding / Decision Resolution
    → Human Review Approval

### Gate 4 — Human Acceptance

Occurs after:

    Implementation
    → Implementation Self-Check
    → Implementation Verification
    → Implementation Review
    → Finding / Corrective Resolution where required, subject to the section 11.1 exception for unresolved optional-security-test findings

### Gate 5 — Human Architecture Decision Approval (conditional)

Occurs, when architecture-decision-required is true, after:

    Approved Requirement
    → Architecture and Security Design
    → Architecture and Security Design Verification
    → Finding / Decision Resolution

Approves the architecture baseline change, the new or superseding ADRs and any accepted residual security or privacy risk. Without it, Implementation Planning must not use the design.

### Gate 6 — Human Release Approval

Occurs after:

    Commit / Push
    → Release Readiness Assessment
    → Release Readiness Verification
    → Finding / Decision Resolution

Approves one exact release candidate for deployment. It does not authorize production deployment.

### Gate 7 — Production Deployment Authorization

Occurs after Human Release Approval and, when a non-production environment is configured, a passing Deployment Verification for the same candidate. Authorizes one production deployment of that candidate, names the executor and, unless withheld, the execution of the approved rollback plan.

### Gate 8 — Operational Acceptance

Occurs after:

    Production Deployment Verification
    → Operational Readiness Assessment
    → Operational Readiness Verification
    → Finding / Corrective Resolution

Accepts the released change into production operation. The work item is COMPLETED here.

### Gate 9 — Human Retirement Approval

Occurs after Retirement Planning and Retirement Plan Verification. Authorizes the retirement plan, including data retention and deletion, before any Retirement Execution.

Only the human can satisfy these gates.

---

## 22. Standard Lifecycle Status

The governed lifecycle may use the following conceptual statuses:

- Not Started
- In Progress
- Verification Pending
- Verification Passed
- Verification With Gaps
- Changes Required
- Blocked
- Human Approval Pending
- Human Acceptance Pending
- Accepted
- Release Approval Pending
- Deployment Authorization Pending
- Deployed
- Rolled Back
- Operational Acceptance Pending
- Operational (Completed)
- Retirement Approval Pending
- Retired

AI-generated verification statuses must not be represented as Human Approval or Human Acceptance.

Execution position must distinguish the governed process, its invocation attempt, attempt progress or termination, the process outcome, and any pending human gate. Starting a process does not establish its completion. Completing an attempt does not establish a successful outcome or authorize progression.

Durable execution recording and recovery must follow section 30.1 of SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md. Execution metadata does not introduce a lifecycle stage or replace an existing artifact, verification result, approval, or acceptance decision.

The current execution position of each Work ID may be summarized on demand with `python scripts/sdlc_evidence.py status` and `resume --work-id <work-id>` (SDLC_ARTIFACT_GOVERNANCE.md §41). These are advisory derived views. They do not set a lifecycle status, and they do not replace the actor's validation of records, authority and preconditions.

---

## 23. Required Traceability

The lifecycle must maintain traceability between:

    Requirement
       ↓
    Requirement Analysis (including the Security and Privacy Screening)
       ↓
    Approved Requirement
       ↓
    Architecture and Security Design (when required)
       ↓
    Implementation Plan
       ↓
    Approved Implementation Plan
       ↓
    Implementation
       ↓
    Implementation Verification
       ↓
    Implementation Review
       ↓
    Human Acceptance
       ↓
    Commit / Push
       ↓
    Release Candidate and Human Release Approval
       ↓
    Deployment per environment and Production Deployment Authorization
       ↓
    Production Deployment Verification
       ↓
    Operational Acceptance

Incidents, rollbacks and post-release reviews trace to the deployed release candidate and to the Work IDs it contains.

Where findings occur, traceability must additionally capture:

    Finding
       ↓
    Investigation
       ↓
    Corrective Decision
       ↓
    Affected Artifact
       ↓
    Approved Change
       ↓
    Re-verification
       ↓
    Re-review

---

### 23.1 Stable Work Item References

For product work, identify the applicable Epic, Feature, Requirement, Task, Bug, or Issue with its canonical Work Item ID and type. Each lifecycle artifact must carry the IDs it concerns and references to its applicable parent and related items. The same Work Item ID follows the same logical item through Requirement Analysis, approved Requirement, Plan, implementation, verification, review, findings or bugs, and Human Acceptance. An ID establishes identity and traceability only; it does not establish approval, completion, verification, or acceptance. Apply SDLC_ARTIFACT_GOVERNANCE.md section 8.5 and SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md section 28.1. Preserve existing identifiers as aliases; do not renumber historical work.
### 23.2 Optional Product GitHub Work-Item Suggestions

At existing product human-gate handoffs identified by the applicable process Guideline, the owning process must include a sanitized advisory suggestion when sufficient safe source material exists; otherwise it must state that no safe suggestion is available and continue. Each suggestion contains exactly one permitted type (`Epic`, `Feature`, `Requirement`, `Task`, `Bug`, or `Issue`), a proposed title, a concise proposed body, and only established parent/related Work Item IDs and source identities. Do not allocate a Work Item ID solely for GitHub or decide human-owned grouping/classification. A Human may create or ignore the suggestion; no item or link is a prerequisite or blocker. Neither content, URL, nor remote state establishes approval, lifecycle status, completion, verification, or acceptance. Governance SDLC work is excluded.

## 24. Detailed Governance Documents

The detailed governance rules for each governed activity are maintained separately.

The complete set of guideline documents is:

- `docs/ai/guidelines/REQUIREMENT_ANALYSIS_GUIDELINES.md`
- `docs/ai/guidelines/REQUIREMENT_ANALYSIS_VERIFICATION_GUIDELINES.md`
- `docs/ai/guidelines/IMPLEMENTATION_PLANNING_GUIDELINES.md`
- `docs/ai/guidelines/REQUIREMENT_UPDATE_GUIDELINES.md`
- `docs/ai/guidelines/IMPLEMENTATION_GUIDELINES.md`
- `docs/ai/guidelines/IMPLEMENTATION_PLAN_VERIFICATION_GUIDELINES.md`
- `docs/ai/guidelines/IMPLEMENTATION_VERIFICATION_GUIDELINES.md`
- `docs/ai/guidelines/IMPLEMENTATION_REVIEW_GUIDELINES.md`
- `docs/ai/guidelines/FINDING_INVESTIGATION_GUIDELINES.md`
- `docs/ai/guidelines/CORRECTIVE_CHANGE_GUIDELINES.md`

The corresponding prompts are maintained under:

`docs/ai/prompts/`

The corresponding request templates are maintained under:

`docs/ai/request/`

The reusable SDLC Process Skills are maintained under:

`.github/skills/`

The controlled SDLC Process Agents are maintained under:

`.github/agents/`

The Skills provide reusable execution procedures for the governed processes. The Agents provide controlled execution boundaries for those procedures.

This document defines the lifecycle relationship between these governance artifacts; the individual Guidelines, Prompts, Requests, Skills, and Agents define their respective responsibilities within the authority established by the master governance documents.

Governance Control Skills and Agents used to audit or remediate the SDLC governance framework are separate from the normal SDLC Process Skills and Agents.

### Separately Reported Portability Assessment Mechanism

This mechanism is outside—not an addition to—the 52-core catalog:
- Guideline: `docs/ai/guidelines/PORTABILITY_ASSESSMENT_GUIDELINES.md`
- Prompt: `docs/ai/prompts/PORTABILITY_ASSESSMENT_PROMPT.md`
- Request: `docs/ai/request/PORTABILITY_ASSESSMENT_REQUEST.md`
- Skill: `.github/skills/portability-assessment/SKILL.md`
- Agent/entry point: `.github/agents/portability-assessment.agent.md`

These references connect the entry point to its governing procedure and invocation inputs. The separate mechanism is governed by section 3.4 of `SDLC_ARTIFACT_GOVERNANCE.md`; the fixed 52-core counts above are unchanged.

### Separately Reported Project Instructions Setup Mechanism

This mechanism is outside the 52-core catalog. It is not an addition to that catalog. Its five artifacts are:
- Guideline: `docs/ai/guidelines/PROJECT_INSTRUCTIONS_SETUP_GUIDELINES.md`
- Prompt: `docs/ai/prompts/PROJECT_INSTRUCTIONS_SETUP_PROMPT.md`
- Request: `docs/ai/request/PROJECT_INSTRUCTIONS_SETUP_REQUEST.md`
- Skill: `.github/skills/project-instructions-setup/SKILL.md`
- Agent/entry point: `.github/agents/project-instructions-setup.agent.md`

The mechanism is governed by section 3.6 of `SDLC_ARTIFACT_GOVERNANCE.md`. Its output is the target project's `.github/copilot-instructions.md`. That file is a project engineering-instruction artifact, not a governance artifact, and it has no approval authority. The fixed 52-core counts above are unchanged.

### Separately Reported Repository Baseline Setup Mechanism

This mechanism is outside the 52-core catalog. Its five artifacts are:
- Guideline: `docs/ai/guidelines/REPOSITORY_BASELINE_SETUP_GUIDELINES.md`
- Prompt: `docs/ai/prompts/REPOSITORY_BASELINE_SETUP_PROMPT.md`
- Request: `docs/ai/request/REPOSITORY_BASELINE_SETUP_REQUEST.md`
- Skill: `.github/skills/repository-baseline-setup/SKILL.md`
- Agent/entry point: `.github/agents/repository-baseline-setup.agent.md`

Its per-file approval, phase and write boundaries are governed by
`SDLC_ARTIFACT_GOVERNANCE.md` §3.7. Governance Audit separately assesses this
mechanism without changing the 52-core catalog.

---

### Separately Reported Optional UI Prototyping Mechanism

This is one separately assessed same-framework mechanism group outside the 52-core catalog; the 52-core count remains unchanged. It has seven connected artifacts: one Guideline, Prompt, and Request, plus separate Creator and independent Verifier Skills and Agents. The two actors are assessed within this single group and must remain independent.

- Guideline: `docs/ai/guidelines/UI_PROTOTYPING_GUIDELINES.md`
- Prompt: `docs/ai/prompts/UI_PROTOTYPING_PROMPT.md`
- Request: `docs/ai/request/UI_PROTOTYPING_REQUEST.md`
- Creator Skill: `.github/skills/ui-prototyping-creator/SKILL.md`
- Creator Agent: `.github/agents/ui-prototyping-creator.agent.md`
- Independent Verifier Skill: `.github/skills/ui-prototyping-verification/SKILL.md`
- Independent Verifier Agent: `.github/agents/ui-prototyping-verification.agent.md`

The optional branch follows Human Requirement Approval and precedes Implementation Planning. A missing or negative repository applicability decision, a per-Requirement skip, unavailable or incompatible template, non-passing Verification, or absent Human Prototype Approval means no prototype is reused and does not block the ordinary lifecycle. Any prototype use must be bound by a distinct Human Prototype Approval and an approved Plan; Implementation Verification checks the Plan-bound conformance. Governed findings and Requirement changes retain their existing routes. The mechanism is governed by `SDLC_ARTIFACT_GOVERNANCE.md` §3.8 and is included as one of the separately assessed groups in `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §42.

---

### Separately Reported Repository Onboarding Mechanism

This mechanism is outside the 52-core catalog. Its five artifacts are:
- Guideline: `docs/ai/guidelines/REPOSITORY_ONBOARDING_GUIDELINES.md`
- Prompt: `docs/ai/prompts/REPOSITORY_ONBOARDING_PROMPT.md`
- Request: `docs/ai/request/REPOSITORY_ONBOARDING_REQUEST.md`
- Skill: `.github/skills/repository-onboarding/SKILL.md`
- Agent/entry point: `.github/agents/repository-onboarding.agent.md`

Its supporting read-only tool is `scripts/sdlc_onboarding.py`. Optional `scripts/sdlc_install.py` automates the separately Human-approved initial repository-local copy/configuration setup under Traceability section 43.7; it is not an Audit, adoption or bypass of onboarding gates. Its discovery, assessment, stage-invocation, configuration and write boundaries are governed by `SDLC_ARTIFACT_GOVERNANCE.md` §3.9 and §40. Governance Audit separately assesses this mechanism as one group in `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §42 without changing the 52-core catalog.

---

### Separately Reported Product Lifecycle Mechanisms

Three separately assessed mechanism groups govern the lifecycle stages before planning and after Commit / Push. They are outside the 52-core catalog; the 52-core count remains unchanged. Each group has seven connected artifacts: one Guideline, Prompt and Request, plus separate creator and independent verifier Skills and Agents that must remain independent.

- **Architecture and Security Design** (`SDLC_ARTIFACT_GOVERNANCE.md` §3.10): `docs/ai/guidelines/ARCHITECTURE_SECURITY_DESIGN_GUIDELINES.md`, `docs/ai/prompts/ARCHITECTURE_SECURITY_DESIGN_PROMPT.md`, `docs/ai/request/ARCHITECTURE_SECURITY_DESIGN_REQUEST.md`, `.github/skills/architecture-security-design/SKILL.md`, `.github/agents/architecture-security-design.agent.md`, `.github/skills/architecture-security-design-verification/SKILL.md`, `.github/agents/architecture-security-design-verification.agent.md`.
- **Release and Deployment** (`SDLC_ARTIFACT_GOVERNANCE.md` §3.11): `docs/ai/guidelines/RELEASE_DEPLOYMENT_GUIDELINES.md`, `docs/ai/prompts/RELEASE_DEPLOYMENT_PROMPT.md`, `docs/ai/request/RELEASE_DEPLOYMENT_REQUEST.md`, `.github/skills/release-deployment/SKILL.md`, `.github/agents/release-deployment.agent.md`, `.github/skills/release-deployment-verification/SKILL.md`, `.github/agents/release-deployment-verification.agent.md`.
- **Production Operations** (`SDLC_ARTIFACT_GOVERNANCE.md` §3.12): `docs/ai/guidelines/PRODUCTION_OPERATIONS_GUIDELINES.md`, `docs/ai/prompts/PRODUCTION_OPERATIONS_PROMPT.md`, `docs/ai/request/PRODUCTION_OPERATIONS_REQUEST.md`, `.github/skills/production-operations/SKILL.md`, `.github/agents/production-operations.agent.md`, `.github/skills/production-operations-verification/SKILL.md`, `.github/agents/production-operations-verification.agent.md`.

Their stages, conditions and Gates 5–9 are defined in sections 4.5, 10 and 21 and in `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §45. Governance Audit assesses each as one group in `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §42.

---

### First-use governance bootstrap

The operational first-use authorization, record-publication, Work ID reservation, recovery, and evidence requirements are defined by `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §30.1 and `SDLC_ARTIFACT_GOVERNANCE.md` §33.1. These requirements establish only the permitted first invocation and do not replace the ordinary Human gates or the separate prospective Master-baseline adoption required by section 42 of the traceability document.

### Governance Amendment Assurance Mechanisms

For each framework improvement request, offer GOVERNED or DIRECT_EDIT under `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` section 47. The following assurance stages describe GOVERNED; DIRECT_EDIT replaces them with bounded source investigation/editing and a final independent complete Audit. It may prepare candidate framework sources before bootstrap and requires no intermediate formal amendment records. All product process controls remain unchanged.

The Framework Direct Edit entry point is `.github/agents/framework-direct-edit.agent.md`, with `.github/skills/framework-direct-edit/SKILL.md`, `docs/ai/guidelines/FRAMEWORK_DIRECT_EDIT_GUIDELINES.md`, `docs/ai/prompts/FRAMEWORK_DIRECT_EDIT_PROMPT.md` and `docs/ai/request/FRAMEWORK_DIRECT_EDIT_REQUEST.md`. It extends the Governance Amendment Application mechanism group without changing the group count or 52-core catalog. Existing governed actors retain their role boundaries and hand off source-maintenance requests instead of self-editing.

Governance Amendment Application, Independent Governance Verification, and Independent Governance Review are three separately reported mechanisms under the same three Master Governance documents. Each has its own Guideline, Prompt, Request, Skill, and Agent under `docs/ai/` and `.github/`. They are outside, and do not change, the 52-core catalog.

The Application bundle is `docs/ai/guidelines/GOVERNANCE_AMENDMENT_APPLICATION_GUIDELINES.md`, `docs/ai/prompts/GOVERNANCE_AMENDMENT_APPLICATION_PROMPT.md`, `docs/ai/request/GOVERNANCE_AMENDMENT_APPLICATION_REQUEST.md`, `.github/skills/governance-amendment-application/SKILL.md`, and `.github/agents/governance-amendment-application.agent.md`. The Verification bundle is `docs/ai/guidelines/INDEPENDENT_GOVERNANCE_VERIFICATION_GUIDELINES.md`, `docs/ai/prompts/INDEPENDENT_GOVERNANCE_VERIFICATION_PROMPT.md`, `docs/ai/request/INDEPENDENT_GOVERNANCE_VERIFICATION_REQUEST.md`, `.github/skills/independent-governance-verification/SKILL.md`, and `.github/agents/independent-governance-verification.agent.md`. The Review bundle is `docs/ai/guidelines/INDEPENDENT_GOVERNANCE_REVIEW_GUIDELINES.md`, `docs/ai/prompts/INDEPENDENT_GOVERNANCE_REVIEW_PROMPT.md`, `docs/ai/request/INDEPENDENT_GOVERNANCE_REVIEW_REQUEST.md`, `.github/skills/independent-governance-review/SKILL.md`, and `.github/agents/independent-governance-review.agent.md`.

Application may apply only the exact governance change explicitly approved for the exact target paths and base/expected-after SHA-256 fingerprints. A Human Approval must identify the application actor and route; the first application that establishes this role requires a separately designated qualified one-time actor. The Application Agent creates durable per-target before/after evidence and stops on any mismatch or partial failure.

Verification and Review are read-only, independent of one another and of proposal preparation and application. Each produces its own evidence-bound result. Neither result is Human Approval. Every governance change declares a tier under `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §44.4.

- **T2 (any Master file or floor control):** effective only after explicit approval, authorized exact application, passing independent Verification, passing independent Review, and the full Audit's `CONSISTENT` result with every required finding/count zero and every mechanism group assessed without unresolved issues. A Master change additionally requires a separate prospective-baseline adoption decision after those gates.
- **T1 (normative non-Master):** keeps approval, exact application, separate independent Verification and Review. It becomes effective on a scoped Audit result of `SCOPED CONSISTENT` with every count zero.
- **T0 (editorial non-Master):** effective after exact approval, exact application, and one independent combined check by the Independent Governance Verification actor. That check covers both verification and review, confirms the tier, and escalates the change on any normative effect. T0 also requires a `SCOPED CONSISTENT` scoped Audit.

A non-Master change does not require Master-baseline adoption. The next full Audit covers every change that was scoped-audited since the previous full Audit.

### Framework Evolution and Continuous Improvement

The framework evolves through versioned releases governed by `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §46 and the `framework_evolution` section of `docs/ai/policy/sdlc-policy.json`:

- Every release has a `MAJOR.MINOR.PATCH` version, an entry in `docs/ai/CHANGELOG.md` and a manifest `compatibility` block. The version class is at least the minimum for the governance change tier.
- A product repository adopts a version only through the upgrade route of §46.5, ending in Human Framework Upgrade Adoption of the exact version and manifest (floor control F15).
- Every Work ID records the framework version at its first attempt and completes under that version. In-flight work is never migrated, so an improved framework never changes work already in progress.
- `scripts/sdlc_upgrade.py`, `scripts/sdlc_regression.py`, `scripts/sdlc_metrics.py` and `.github/workflows/sdlc-framework-checks.yml` provide read-only upgrade planning, regression, compatibility testing, process metrics, amendment analytics and improvement-feedback triage. Their output is advisory and never a Human decision, verification, audit or gate.
- Framework Improvement Proposals may be raised at any time and never block product work. An accepted proposal offers the framework-change routes in section 47. A Human may also request DIRECT_EDIT without creating a formal improvement proposal.

DIRECT_EDIT always requires a complete, distinct read-only Governance Audit, never a scoped Audit or a regression substitute. Its authorized automatic correction loop preserves Audit history and stops on missing authorization, independence, scope or progress. Before bootstrap/Audit it is CANDIDATE - AUDIT PENDING; after CONSISTENT it is AUDITED CANDIDATE - ADOPTION PENDING. Separate baseline and product upgrade adoption, existing Work-ID pins and product gates are unchanged.

These tools and records belong to the existing mechanism groups and do not change the 52-core catalog.

---

## 25. Governance Conflict Rule

If this document conflicts with a detailed guideline, the conflict must be identified and resolved through the governed document-maintenance process.

AI must not silently choose one interpretation and modify the other document.

Until the conflict is resolved, the affected process must be treated as requiring human decision.

---

## 26. Final Governance Principle

The governed SDLC follows this fundamental sequence:

> AI analyses and prepares.  
> AI independently verifies.  
> Human decides and approves.  
> AI implements.  
> AI independently verifies the complete implementation.  
> AI reviews.  
> Human accepts.

For findings:

> Finding → Investigation → Corrective Decision → Required Human Approval → Approved Change → Complete Verification → Review → Human Acceptance.

No stage may silently bypass the applicable verification, approval, or acceptance gate.