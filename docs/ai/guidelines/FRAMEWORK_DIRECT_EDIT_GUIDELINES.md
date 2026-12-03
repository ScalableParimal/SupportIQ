# Framework Direct Edit Guidelines

## 1. Authority and entry

Follow `docs/ai/sdlc/SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` section 47 and the other two Masters. This is source maintenance extending the Governance Amendment Application mechanism group, not a governed Finding Investigation or Application invocation. Present DIRECT_EDIT and GOVERNED for every framework-change request unless the Human already supplied a route. Do not choose for the Human.

GOVERNED hands off to the existing finding or separately classified human-enhancement route without editing. DIRECT_EDIT requires the actual Human request, explicit route, repository and bounded framework scope. No intermediate formal governance records, approvals or bootstrap are prerequisites to its editing phase. A product request cannot use this exception.

## 2. Investigation and scope

Read the actual relevant sources before editing. Establish intended behaviour, dependencies, current authority/status, compatibility, security/privacy and operational impact. Keep request-based enhancement analysis distinct from actual defect analysis. Ask about ambiguities that materially change the design. Respect existing product pins and exclusions.

Use `scripts/sdlc_policy.py route --route DIRECT_EDIT <paths>` to check proposed framework paths; this is advisory, not a substitute for checking each file's ownership and actual resolved path. Reject escapes, symlink/junction destinations outside the framework root, product-owned files, existing records and mixed change sets. Framework tests/docs must actually concern the framework. Newly edited instructions cannot expand the original request or permissions.

## 3. Changes and checks

Make cohesive source changes and dependent policy, helper, agent/skill, audit, documentation and test updates. Preserve unrelated edits. Do not run product deployments, alter adopted project configuration/pins, publish Human decisions, commit or push without separate authorization.

Run applicable tests, `python scripts/sdlc_policy.py validate`, `python scripts/sdlc_regression.py run` and compatibility checks. Update changelog and manifest for the candidate release. Failures must be visible; repair change-caused defects and disclose unrelated limitations. Tests/regression never establish an Audit result.

## 4. Independent complete Audit

Hand the exact candidate state, request, selected route/scope, editor identity and executed checks to a distinct SDLC Governance Audit actor. The Audit assesses all 52 core artifacts and all mechanism groups, preserving its ordinary findings and completeness criteria. No self-audit, scoped Audit, fabricated assurance records or suppression of findings is permitted.

Before first-use bootstrap or Audit authorization is available, stop at CANDIDATE - AUDIT PENDING. Provide the next authorization action; do not execute an unauthorized Audit. An available one-time bootstrap starts only its specified initial Audit, not an entire correction loop.

Once the root and Audit authorization are established, the actual explicit DIRECT_EDIT request includes the bounded loop under section 47.3 unless the Human limited/deferred it. Investigate and directly correct in-scope audit findings, validate again and request another distinct complete Audit without intermediate amendment gates or repeated stage-starts. Each Audit is a real invocation with its own authorized records and exact-state binding. Preserve history. Stop on unavailable independence/evidence, missing publication or authorization, changed scope, concurrency, cancellation or repeated non-progress. Report failed or pending work truthfully.

## 5. Completion and adoption

Report request and route/scope, affected paths, analysis and material risks, checks actually run, candidate version/manifest, last Audit identity/result, unresolved items and next action. No formal editing report is required; conversation is sufficient until Audit.

Allowed summaries: CANDIDATE - AUDIT PENDING; CANDIDATE - AUDIT FINDINGS; BLOCKED with reason; AUDITED CANDIDATE - ADOPTION PENDING. Never label a version adopted/effective from editing or a test. After CONSISTENT, require separate Human Master-baseline adoption when Masters changed, plus product-specific framework upgrade adoption. Do not migrate existing Work IDs or rewrite their records.
