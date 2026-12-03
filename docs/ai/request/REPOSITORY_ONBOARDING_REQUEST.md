# Request: Repository Onboarding

Read and follow `docs/ai/prompts/REPOSITORY_ONBOARDING_PROMPT.md` and
`docs/ai/guidelines/REPOSITORY_ONBOARDING_GUIDELINES.md`.

## Work ID

- Work ID: [reserved `repository-onboarding-<uuid-v4>` once the product root is adopted, or conversation-only before adoption]

Follow `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` section 30.1. Before the
product root is adopted, the run reports in conversation and publishes
nothing.

## Request fields

- Target: [repository root, canonical identity, branch and commit, or "current repository"]
- Authorized human: [identity/role]
- Requested scope: [ASSESS ONLY / PREPARE NEXT STAGE / PROPOSE CONFIGURATION / PLAN INSTALLATION / APPLY APPROVED INSTALLATION]
- Framework source for installation: [explicit separate Git checkout/root/identity, or none]
- Installation approval: [actual Human approval binding the complete plan SHA-256 and exact new configuration bytes/hash, or NOT SUPPLIED]
- Stage to invoke: [gate and agent with fresh human stage-start evidence, or none]
- Known limitations: [tool availability, privacy, concurrent writers or none]

The request does not approve the configuration, adopt any root or baseline,
decide any blocker, start a stage without a separate stage-start, or authorize
commit or push.
