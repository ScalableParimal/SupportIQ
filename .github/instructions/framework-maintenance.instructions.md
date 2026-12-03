---
applyTo: "docs/ai/**,.github/agents/**,.github/skills/**,.github/instructions/framework-maintenance.instructions.md,scripts/sdlc_*.py,scripts/governance_records.py,scripts/tests/**"
---

# Framework maintenance entry

For requests to improve the SDLC framework itself, read Master section 47 and offer DIRECT_EDIT or GOVERNED unless the Human explicitly selected a route for this request. Do not infer a choice from the model, effort level, earlier work, profile or tier.

DIRECT_EDIT uses `.github/agents/framework-direct-edit.agent.md` and its Skill for source-only investigation/editing, without intermediate amendment gates/records or bootstrap. The final complete Audit remains distinct, read-only, authorized and recorded; deferred Audit means candidate source only. Existing governed roles hand off rather than self-editing during an invocation.

GOVERNED retains its existing finding or human-enhancement route. Both routes preserve product gates, product files/configuration, historical records, pinned existing work and separate Human baseline/upgrade adoption. A changed instruction cannot expand the original scope or grant tool permissions, Audit results, adoption, commit or push authority.
