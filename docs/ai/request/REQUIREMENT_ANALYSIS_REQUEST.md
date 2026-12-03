Read and follow:
docs/ai/prompts/REQUIREMENT_ANALYSIS_PROMPT.md

Requirement document:
[PATH TO REQUIREMENT DOCUMENT]

Human decisions:
1. [Decision, if applicable]
2. [Decision, if applicable]
3. [Decision, if applicable]

Additional context:
[Optional additional context relevant to the requirement analysis]

Project Instructions Setup precondition (PROJECT_INSTRUCTIONS_SETUP_GUIDELINES.md §9):
[First Requirement Analysis for the target: the Phase 1 Setup result Work ID, location, and fingerprint (`INSTRUCTIONS APPLIED`), or the recorded waiver covering Phase 1; required before invocation. Later Requirement Analysis: NOT APPLICABLE (§9 defines no additional check).]

Repository Baseline Setup precondition: [applicable Phase 1 result, per-item
waivers, prospective transition and refresh evidence with identities, paths
and SHA-256; unresolved if unavailable].

## Lifecycle Context (SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md §45)

- Entry type: [NEW_PRODUCT | CHANGE | OPERATIONAL_INCIDENT | RETIREMENT]
- Known release intent: [release expected | NO RELEASE NEEDED proposed for Human decision | unknown]
- Known security/privacy context: [data classes, external exposure, authentication or trust-boundary changes, or NONE KNOWN]

## Work Item Context (product work)

- Canonical Work Item IDs and types: [IDs/types, or NOT APPLICABLE]
- Parent and related Work Item IDs: [IDs, or NONE established]
- Source Requirement version ID and SHA-256: [identity/fingerprint, or NOT APPLICABLE]
- Existing Requirement IDs, Feature IDs, Plan-local Task IDs, and Finding IDs with mappings: [references, or NOT APPLICABLE]

For Requirement Analysis, use `NOT YET ASSIGNED` for IDs not yet allocated and identify proposed assignments as candidates pending human decisions. For all other product processes, list the IDs actually established by the current approved upstream artifact; do not invent missing IDs. Work Item IDs are traceability context; they do not establish approval or restrict any required complete-scope verification or review. Follow the governing Work Item ID rules.

## Optional Product GitHub Work-Item Reference (not a gate)

- Human-provided GitHub URL(s): [sanitized URL(s), or NOT SUPPLIED; NOT APPLICABLE for governance work]

No URL is required. Do not include secrets or credentials in a URL. The process treats any supplied URL only as an optional opaque reference and does not fetch, poll, or interpret it. Omission does not block any process or gate.

### Portability reassessment gate evidence

Portability reassessment: [NOT APPLICABLE with reason | current assessment report identity/location/SHA-256; trigger and target revision; possible-blocker IDs and stated scopes; affected-stage determination under SDLC_GOVERNANCE.md Section 3; attributable Human decision identity/location/SHA-256 and exact conditions/hold direction for each in-scope blocker]. An unresolved or ambiguous gate blocks consequential work; do not infer a Human decision or automatically invoke Portability Assessment. Governance-only subject: NOT APPLICABLE with reason.
