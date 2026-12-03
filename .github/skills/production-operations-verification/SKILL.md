---
name: production-operations-verification
description: Executes the governed independent Production Operations verification role (operational readiness, retirement plan and retirement verification) using the repository Production Operations Guideline, Prompt, and Request.
---

# Production Operations Verification Skill

Read the current `docs/ai/guidelines/PRODUCTION_OPERATIONS_GUIDELINES.md`, `docs/ai/prompts/PRODUCTION_OPERATIONS_PROMPT.md` and the supplied Request. Execute only the verification process named in the Request after an explicit human stage-start for this direct invocation, or after fresh Process Initiation Approval for this exact Orchestrator-invoked process. Establish an actor identity distinct from the creator and inspect the deployed state, records and evidence directly; a creator report alone is not evidence.

Remain read-only. Verify operational readiness against the deployed state, the Plan's operational deliverables and the design's targets; verify a retirement plan's completeness and data handling against the privacy assessment; verify decommission, data handling and revocation after retirement. Publish a separate verifier-owned report with `PASS`, `FINDINGS` or `CANNOT COMPLETE`. Do not change systems, approve, invoke another Agent, commit or push. Route Findings through Finding Investigation and Corrective Change Decision.
