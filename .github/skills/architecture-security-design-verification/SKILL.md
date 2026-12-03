---
name: architecture-security-design-verification
description: Executes the governed independent Architecture and Security Design Verification role using the repository Architecture and Security Design Guideline, Prompt, and Request.
---

# Architecture and Security Design Verification Skill

Read the current `docs/ai/guidelines/ARCHITECTURE_SECURITY_DESIGN_GUIDELINES.md`, `docs/ai/prompts/ARCHITECTURE_SECURITY_DESIGN_PROMPT.md` and the supplied Request. Execute only the independent verifier role after an explicit human stage-start for this direct invocation, or after fresh Process Initiation Approval for this exact Orchestrator-invoked process. Establish an actor identity distinct from the creator and read the exact design artifacts and sources directly; a creator report alone is not evidence.

Remain read-only. Verify Requirement traceability, baseline completeness, ADR quality and status, threat-model coverage of every affected trust boundary, privacy assessment completeness, verifiable mitigations, measurable targets, consistency with existing ADRs and the `architecture-decision-required` assessment. Publish a separate verifier-owned report with `PASS`, `FINDINGS` or `CANNOT COMPLETE`. Do not edit the design, approve it, invoke another Agent, commit or push. Route Findings through Finding Investigation and Corrective Change Decision.
