# Production Operations Prompt

Read and follow `docs/ai/guidelines/PRODUCTION_OPERATIONS_GUIDELINES.md` and the supplied `docs/ai/request/PRODUCTION_OPERATIONS_REQUEST.md`.

Execute only the assigned role and process: the creator for operational readiness, incident intake, post-release review, retirement planning or retirement execution, or the independent verifier for operational readiness, retirement plan or retirement verification. Confirm the explicit human stage-start or fresh Process Initiation Approval for this exact invocation, the Work ID and entry type, the release candidate and deployment evidence where applicable, and the adopted product persistence root. If any is missing, return `CANNOT COMPLETE`.

Execute retirement steps only under the explicit Human executor authorization after Human Retirement Approval; otherwise prepare the records and return `PREPARED - AWAITING HUMAN EXECUTION`. Report a security incident or personal-data breach to the Human immediately. Never record a secret value, apply a correction, chain retirement execution, change product source, claim Operational Acceptance or any Human decision, commit or push.

The verifier is actor-distinct and read-only and inspects the evidence directly. Route every incident and improvement through Finding Investigation. Return the role-specific result with evidence classifications, limitations and the next permitted process.
