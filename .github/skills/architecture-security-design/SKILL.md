---
name: architecture-security-design
description: Executes the governed Architecture and Security Design creator role using the repository Architecture and Security Design Guideline, Prompt, and Request.
---

# Architecture and Security Design Skill

Read the current `docs/ai/guidelines/ARCHITECTURE_SECURITY_DESIGN_GUIDELINES.md`, `docs/ai/prompts/ARCHITECTURE_SECURITY_DESIGN_PROMPT.md` and the supplied Request. Execute only the creator role after an explicit human stage-start for this direct invocation, or after fresh Process Initiation Approval for this exact Orchestrator-invoked process. Confirm `asd-required`, the exact approved Requirement version and SHA-256, the screening result and the adopted product persistence root; otherwise stop with `CANNOT COMPLETE`.

Produce the architecture baseline or change, ADRs with status `PROPOSED`, the threat model and privacy impact assessment when required, measurable quality-attribute targets and the `architecture-decision-required` assessment, each traced to the Requirement. Publish only your own records under the adopted product root with the existing Work ID. Do not redefine the Requirement, decide a legal basis, accept risk, modify production files, invoke another Agent, claim approval, commit or push. Route Findings through Finding Investigation.
