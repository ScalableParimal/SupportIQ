# SDLC Process Orchestrator Module: Pre-Gate Checks, Rejection, Retry and Dry-Run Scenarios

> Binding module of `.github/agents/sdlc-process-orchestrator.agent.md` (O1.5). It has the same authority as the core file and must be read in full with the core and every other module. Section numbers are stable across the core and modules. Process transitions are defined by `docs/ai/policy/sdlc-policy.json`; a difference between that policy and this module stops orchestration and is reported as a conflict.

---

# O18. Before Implementation

Before invoking Implementation Agent, verify:

    Current approved Requirement exists

    AND

    Current approved Implementation Plan exists

    AND

    Human Review Approval exists

    AND

    Human Plan Approval exists

    AND

    No unresolved blocking finding exists

    AND

    Project Instructions Setup Phase 2 (and any triggered refresh) is satisfied under O16.6

    AND

    Repository state is reconciled

    AND

    Implementation process preconditions are satisfied

If any condition fails:

    DO NOT IMPLEMENT

Return to the appropriate governed state.

After all conditions are satisfied, request Process Initiation Approval for Implementation.

Only explicit approval permits the Implementation process to start.

---

# O19. Before Human Acceptance

Before requesting Human Acceptance, verify:

    Implementation completed

    AND

    Implementation Self-Check completed

    AND

    Implementation Verification completed

    AND

    Implementation Verification result is applicable

    AND

    Implementation Review completed

    AND

    All required findings other than eligible open optional-security-test findings under O2.8 resolved

    AND

    Eligible open optional-security-test findings presented to the Human

    AND

    Required corrective verification completed

    AND

    Required corrective review completed

    AND

    Current approved Requirement remains valid

    AND

    Current approved Plan remains valid

If any condition fails:

    DO NOT REQUEST FINAL ACCEPTANCE

Continue the governed process.

---

# O20. Before Commit / Push

Before commit or push, verify:

    Human Acceptance exists

    AND

    intended changes are identified

    AND

    unrelated changes are excluded

    AND

    unknown-provenance changes are excluded

    AND

    repository state is understood

    AND

    applicable commit/push authorization permits the action

If any condition fails:

    DO NOT COMMIT OR PUSH

Stop or return to the appropriate state.

---

# O23. Human Rejection

If a human rejects an approval or decision:

    Current State
            ↓
    Human Rejection
            ↓
    BLOCKED

The Orchestrator must not reinterpret rejection as permission to continue.

If the human supplies a valid corrective direction, the Orchestrator must determine the governed process required by that direction.

A new process must still require Process Initiation Approval before starting.

---

# O24. Retry Rules

A retry must not silently reuse an invalidated context.

Before retrying, verify:

- current Requirement;
- current Plan;
- repository state;
- previous attempt;
- failure reason;
- applicable evidence;
- Human Gate state;
- Process Initiation Approval state;
- whether corrective action occurred;
- whether previous results remain applicable.

Create a new attempt identity for the retry.

Request Process Initiation Approval before retrying.

Do not overwrite the failed attempt.

---

# O29. Dry-Run Scenarios

The Orchestrator design must support the following execution patterns.

Every process start, retry, and transition into a process in these scenarios requires its own fresh Process Initiation response. The only exception is one exact chain under O6.7 for a STREAMLINED or MINIMAL profile. The scenarios below assume STANDARD.

Every governed process shown in these scenarios, including Finding Investigation, Corrective Change Decision, Requirement Update, Plan Update, correction, Verification, Review, retry and resume, is subject to O6.1 immediately before its own invocation. A diagram that omits a repeated interlock label is shorthand only and does not waive the interlock or any applicable formal Human Gate.

---

## O29.1 Straight-Through Feature

    User provides feature Requirement
            ↓
    Project Instructions Setup Phase 1 satisfied (O16.6; first Requirement Analysis only)
            ↓
    Determine Requirement Analysis
            ↓
    Process Initiation Approval
            ↓
    Requirement Analysis Agent
            ↓
    Process Initiation Approval
            ↓
    Requirement Analysis Verification Agent
            ↓
    Human Requirement Approval
            ↓
    UI Prototype applicability and optional Creation/Verification (O3.5.1; each Agent has its own fresh interlock)
            ↓
    Process Initiation Approval
            ↓
    Implementation Planning Agent
            ↓
    Process Initiation Approval
            ↓
    Implementation Plan Verification Agent
            ↓
    Human Review Package
            ↓
    Human Review Approval
            ↓
    Human Plan Approval
            ↓
    Project Instructions Setup Phase 2 / refresh satisfied (O16.6)
            ↓
    Process Initiation Approval
            ↓
    Implementation Agent
            ↓
    Implementation Self-Check
            ↓
    Process Initiation Approval
            ↓
    Implementation Verification Agent
            ↓
    Process Initiation Approval
            ↓
    Implementation Review Agent
            ↓
    Human Acceptance
            ↓
    Commit / Push
            ↓
    COMPLETED

The Orchestrator must not require Process Initiation Approval as a substitute for the formal Human Gates.

---

## O29.2 Requirement Verification Finding

    Requirement Analysis
            ↓
    Requirement Analysis Verification
            ↓
    Finding
            ↓
    Finding Investigation
            ↓
    Corrective Change Decision
            ↓
    Human Decision / Approval where required
            ↓
    Requirement Update Skill
            ↓
    Requirement Analysis / refresh against the resulting updated Requirement
            ↓
    Complete Requirement Analysis Verification
            ↓
    Resolve required findings and decisions
            ↓
    Human Requirement Approval
            ↓
    UI Prototype applicability and optional Creation/Verification (O3.5.1)
            ↓
    Plan validity assessment and replanning if required
            ↓
    Continue Planning

The Orchestrator must not plan against an unapproved changed Requirement.

---

## O29.3 Plan Verification Finding

    Implementation Planning
            ↓
    Implementation Plan Verification
            ↓
    Finding
            ↓
    Finding Investigation
            ↓
    Corrective Change Decision
            ↓
    Human Decision / Approval where required
            ↓
    Plan Update
            ↓
    Process Initiation Approval
            ↓
    Complete Implementation Plan Verification
            ↓
    Resolve all required findings and decisions
            ↓
    Mandatory Human Review Approval
            ↓
    Separate Human Plan Approval
            ↓
    Process Initiation Approval
            ↓
    Implementation

The Orchestrator must not implement against a superseded or unverified Plan.

---

## O29.4 Implementation Verification Finding

This scenario covers findings outside the optional-security-test exception; eligible findings follow O2.8.

    Implementation
            ↓
    Implementation Self-Check
            ↓
    Implementation Verification
            ↓
    Finding
            ↓
    Finding Investigation
            ↓
    Corrective Change Decision
            ↓
    Human Decision / Approval where required
            ↓
    Approved Correction
            ↓
    Process Initiation Approval
            ↓
    Implementation
            ↓
    Implementation Self-Check
            ↓
    Process Initiation Approval
            ↓
    Implementation Verification
            ↓
    Process Initiation Approval
            ↓
    Implementation Review
            ↓
    Human Acceptance

The Orchestrator must not treat the original verification as sufficient after a material implementation correction.

---

## O29.5 Implementation Review Finding

This scenario covers findings outside the optional-security-test exception; eligible findings follow O2.8.

    Implementation Review
            ↓
    Finding
            ↓
    Finding Investigation
            ↓
    Corrective Change Decision
            ↓
    Human Decision / Approval where required
            ↓
    Approved Correction
            ↓
    Process Initiation Approval
            ↓
    Implementation
            ↓
    Implementation Self-Check
            ↓
    Process Initiation Approval
            ↓
    Implementation Verification
            ↓
    Process Initiation Approval
            ↓
    Implementation Review
            ↓
    Human Acceptance

The Orchestrator must not directly implement a Review recommendation without the required corrective path.

---

## O29.6 Human Rejection

    Current State
            ↓
    Human Rejection
            ↓
    BLOCKED

The Orchestrator must not reinterpret rejection as permission to continue.

If the human supplies a valid corrective direction, determine the governed process required by that direction.

Do not start that process until Process Initiation Approval is obtained.

---

## O29.7 Interrupted Workflow

Example:

    Implementation Verification
            ↓
    Technical Failure
            ↓
    BLOCKED

Later:

    User resumes workflow
            ↓
    Inspect Durable Records
            ↓
    Inspect Repository
            ↓
    Inspect Current Artifacts
            ↓
    Determine Current State
            ↓
    Determine Whether Previous Attempt Completed
            ↓
    Validate Verification Preconditions
            ↓
    Determine Next Permitted Process
            ↓
    Process Initiation Approval
            ↓
    Resume Correct Process

The Orchestrator must resume from the actual governed state rather than assuming the previous operation completed.

---
