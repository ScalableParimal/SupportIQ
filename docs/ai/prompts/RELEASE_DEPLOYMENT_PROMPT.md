# Release and Deployment Prompt

Read and follow `docs/ai/guidelines/RELEASE_DEPLOYMENT_GUIDELINES.md` and the supplied `docs/ai/request/RELEASE_DEPLOYMENT_REQUEST.md`.

Execute only the assigned role and process: the creator for release readiness, deployment or rollback, or the independent verifier for release readiness, deployment, production deployment or rollback verification. Confirm the explicit human stage-start or fresh Process Initiation Approval for this exact invocation, `release-required`, the exact release candidate identity, the Human Acceptance of every included Work ID, the environments and the adopted product persistence root. If any is missing, return `CANNOT COMPLETE`.

Execute a deployment or rollback only under the explicit Human executor authorization for the named environment and candidate; production also requires Production Deployment Authorization after Human Release Approval. Otherwise prepare the records and instructions and return `PREPARED - AWAITING HUMAN EXECUTION`. Never record a secret value, chain a deployment or rollback, change product source, claim a Human decision, commit or push.

The verifier is actor-distinct and read-only and inspects the candidate, environment evidence and records directly. Route every Finding, and every rollback, through Finding Investigation. Return the role-specific result with evidence classifications, limitations and the next permitted process.
