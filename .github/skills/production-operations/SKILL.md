---
name: production-operations
description: Executes the governed Production Operations creator role (operational readiness, incident intake, post-release review and retirement) using the repository Production Operations Guideline, Prompt, and Request.
---

# Production Operations Skill

Read the current `docs/ai/guidelines/PRODUCTION_OPERATIONS_GUIDELINES.md`, `docs/ai/prompts/PRODUCTION_OPERATIONS_PROMPT.md` and the supplied Request. Execute only the creator process named in the Request after an explicit human stage-start for this direct invocation, or after fresh Process Initiation Approval for this exact Orchestrator-invoked process. Confirm the Work ID, entry type, required release and deployment evidence and the adopted product persistence root; otherwise stop with `CANNOT COMPLETE`.

Prepare the Operational Readiness Assessment, incident record, post-release review or retirement plan as the Guideline requires. Execute retirement steps only after Human Retirement Approval and under an explicit Human executor authorization; otherwise return `PREPARED - AWAITING HUMAN EXECUTION`. Report a security incident or personal-data breach to the Human immediately. Never record a secret value, apply a correction, change product source, invoke another Agent, claim a Human decision, commit or push. Route incidents and improvements through Finding Investigation.
