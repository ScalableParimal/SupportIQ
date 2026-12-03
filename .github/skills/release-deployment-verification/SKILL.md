---
name: release-deployment-verification
description: Executes the governed independent Release and Deployment verification role (release readiness, deployment, production deployment and rollback verification) using the repository Release and Deployment Guideline, Prompt, and Request.
---

# Release and Deployment Verification Skill

Read the current `docs/ai/guidelines/RELEASE_DEPLOYMENT_GUIDELINES.md`, `docs/ai/prompts/RELEASE_DEPLOYMENT_PROMPT.md` and the supplied Request. Execute only the verification process named in the Request after an explicit human stage-start for this direct invocation, or after fresh Process Initiation Approval for this exact Orchestrator-invoked process. Establish an actor identity distinct from the creator and inspect the candidate, environment evidence and records directly; a creator report alone is not evidence.

Remain read-only. Verify candidate identity, Human Acceptance of every Work ID, quality gate evidence, deployment and rollback plan completeness, absence of secret values, deployed version identity, smoke, health and monitoring checks and the rollback-trigger evaluation. Publish a separate verifier-owned report with `PASS`, `FINDINGS`, `ROLLBACK REQUIRED` or `CANNOT COMPLETE`. Do not deploy, roll back, approve, invoke another Agent, commit or push. Route Findings through Finding Investigation and Corrective Change Decision.
