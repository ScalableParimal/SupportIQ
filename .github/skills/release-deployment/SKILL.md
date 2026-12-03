---
name: release-deployment
description: Executes the governed Release and Deployment creator role (release readiness, deployment, production deployment and rollback) using the repository Release and Deployment Guideline, Prompt, and Request.
---

# Release and Deployment Skill

Read the current `docs/ai/guidelines/RELEASE_DEPLOYMENT_GUIDELINES.md`, `docs/ai/prompts/RELEASE_DEPLOYMENT_PROMPT.md` and the supplied Request. Execute only the creator process named in the Request after an explicit human stage-start for this direct invocation, or after fresh Process Initiation Approval for this exact Orchestrator-invoked process. Confirm `release-required`, the exact release candidate, the Human Acceptance of every included Work ID, the environments and the adopted product persistence root; otherwise stop with `CANNOT COMPLETE`.

Prepare the Release Readiness Assessment, deployment records or rollback records as the Guideline requires. Run commands only under an explicit Human executor authorization for the named environment and candidate, and for production only after Production Deployment Authorization; otherwise return `PREPARED - AWAITING HUMAN EXECUTION`. Never record a secret value, chain a deployment or rollback, change product source, invoke another Agent, claim a Human decision, commit or push. Route Findings and every rollback through Finding Investigation.
