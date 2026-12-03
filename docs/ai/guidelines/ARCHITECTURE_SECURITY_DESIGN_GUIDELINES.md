# Architecture and Security Design Guidelines

## 1. Purpose and authority

This guideline governs one separately reported mechanism group with two actors: an Architecture and Security Design (ASD) creator and an independent ASD verifier. The group is outside the 52-core catalog and is governed by `SDLC_GOVERNANCE.md` §4.5 and §21 Gate 5, `SDLC_ARTIFACT_GOVERNANCE.md` §3.10 and `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §45. The three Masters remain authoritative. Exact conditions and transitions come from `docs/ai/policy/sdlc-policy.json`.

ASD turns one approved Requirement into a verified architecture and security design that Implementation Planning must honour. It does not redefine the Requirement, plan tasks, change production files, or grant any Human decision.

## 2. Entry and preconditions

ASD runs after Human Requirement Approval when the condition `asd-required` is true: a NEW_PRODUCT entry, a change to the architecture or a trust boundary, or a Security and Privacy Screening result of FULL. When the recorded condition is false, record the skip with its basis and continue to Implementation Planning. An unrecorded condition is treated as true.

Each actor requires either an explicit human stage-start for this exact direct invocation or a fresh Process Initiation Approval for this exact Orchestrator-invoked process. Neither actor is chained. Required inputs are the Work ID, the exact approved Requirement version and SHA-256, the Requirement Analysis with its screening result, the existing architecture baseline and ADRs (or a statement that none exist), and the adopted product persistence root. If an input is missing, stop with `CANNOT COMPLETE` and state what is needed.

## 3. Architecture baseline and ADRs

The creator records the architecture baseline for a new product, or the exact change to the current baseline: components and responsibilities, interfaces and contracts, data stores and data flows, external dependencies, and deployment topology per environment. Every design element traces to a Requirement item or a non-functional target.

Each significant decision is an Architecture Decision Record with an identifier, status (`PROPOSED`, `ACCEPTED` by Human decision only, `SUPERSEDED`), context, considered options, decision, consequences and the Requirement items it serves. Never edit an accepted ADR; supersede it with a new ADR.

## 4. Threat model and privacy impact assessment

For every affected trust boundary, the threat model lists assets, entry points, threats (for example by STRIDE category), likelihood and impact, mitigations and residual risk. Mitigations are written as verifiable controls that Implementation Verification can check.

The privacy impact assessment lists the personal, regulated or sensitive data processed, purposes, the legal basis as recorded by the Human, retention and deletion, recipients and transfers, data-subject rights and the safeguards. The AI never decides a legal basis or accepts a residual risk; it records the open decision for the Human.

When the screening result is FULL, both artifacts are mandatory. When ASD runs only for architecture reasons, record the screening result and a short security and privacy statement instead of a full threat model, unless the design introduces a FULL trigger, in which case both become mandatory.

## 5. Quality-attribute targets and planning handoff

Record measurable quality-attribute targets derived from the Requirement's non-functional requirements: performance, availability, scalability, recoverability, accessibility, compatibility, maintainability and observability. Each target names how it will be tested. Implementation Planning must map every target and every threat-model mitigation to plan tasks and tests; Implementation Plan Verification, Implementation Verification and Implementation Review use the current verified design as an upstream source.

## 6. Independent verification

The verifier is actor-distinct from the creator and read-only. It reads the exact design artifacts and sources directly and checks: traceability to the approved Requirement, completeness of the baseline, ADR quality and status, threat-model coverage of every affected trust boundary, privacy assessment completeness, verifiable mitigations, measurable targets, consistency with existing ADRs and repository constraints, and the correctness of the recorded `architecture-decision-required` condition. It reports `PASS`, `FINDINGS` or `CANNOT COMPLETE`.

## 7. Human Architecture Decision Approval

`architecture-decision-required` is true when the design changes the architecture baseline, records a new or superseding ADR, or leaves a security or privacy risk that needs Human acceptance. Then, after a passing verification, the Human approves the exact design version by an attributable decision that binds the Work ID, Requirement version, design identity and SHA-256, verifier report and any accepted residual risk. Only then do ADRs become `ACCEPTED`. Without it, Implementation Planning must not use the design. A changed design needs fresh verification and approval.

## 8. Findings, records and outcomes

Route every Finding through Finding Investigation and Corrective Change Decision. A needed Requirement change follows the Requirement Update path. Publish records only under the adopted product persistence root with the existing Work ID, under the record-publication permission of `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §30.1 and `SDLC_ARTIFACT_GOVERNANCE.md` §33.1. No actor modifies production files, approves, claims approval, commits or pushes.

Creator outcomes: `DESIGN READY FOR VERIFICATION`, `SKIPPED - CONDITION FALSE`, `CANNOT COMPLETE`. Verifier outcomes: `PASS`, `FINDINGS`, `CANNOT COMPLETE`. Next permitted processes follow `python scripts/sdlc_policy.py next`.
