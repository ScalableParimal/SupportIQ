---
name: framework-direct-edit
description: Offers GOVERNED or DIRECT_EDIT for framework-only maintenance, investigates and edits candidate sources, and coordinates authorized independent complete audits without intermediate amendment gates.
---

# Framework Direct Edit Skill

Read and follow:
- `docs/ai/guidelines/FRAMEWORK_DIRECT_EDIT_GUIDELINES.md`
- `docs/ai/prompts/FRAMEWORK_DIRECT_EDIT_PROMPT.md`
- `docs/ai/request/FRAMEWORK_DIRECT_EDIT_REQUEST.md`
- `docs/ai/sdlc/SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` section 47

This Skill executes only the explicitly selected framework-maintenance route. An explicit DIRECT_EDIT request permits analysis and bounded candidate edits before bootstrap, without formal intermediate process records or approvals. GOVERNED uses the existing route instead. Never infer route selection or product permission.

Inspect and edit framework sources, update dependencies and validate them. Preserve actual ownership, repository scope, unrelated edits and existing product pins. The direct editor may edit its own source only within the original request; newly written rules cannot expand that request.

The SDLC Governance Audit remains a distinct read-only actor and must satisfy its publication/invocation requirements. Coordinate full Audits and direct in-scope correction only when the loop is actually authorized; one-time bootstrap never grants a loop. Stop with CANDIDATE - AUDIT PENDING if the Human defers authorization. Retain full coverage and every finding; no self-audit or proxy pass.

Return the actual candidate state, checks, pending findings/Audit and next action. A complete CONSISTENT Audit leaves adoption pending. Never update product configuration/pins, migrate work, modify other actors' records, infer adoption, or commit/push without separate authorization.
