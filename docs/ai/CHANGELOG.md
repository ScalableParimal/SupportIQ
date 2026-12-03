# SDLC Framework Changelog

Every framework version has one entry. The version follows semantic versioning as defined in `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §46.2:

- **MAJOR**: a product repository must act before using the version.
- **MINOR**: a backward-compatible new capability or normative change that needs no product action.
- **PATCH**: an editorial change or a tooling fix that keeps every output contract.

Each entry states its class, the oldest version from which a direct upgrade is supported, any breaking changes (separated by `;`) and migration notes. `python scripts/sdlc_onboarding.py manifest --write --framework-version <version>` refuses to write a manifest without a matching entry. A version label or changelog entry never approves, verifies or adopts anything.

## [3.3.0] - 2026-12-03

- Class: MINOR
- Upgrade from: 3.1.0
- Breaking changes: none

### Improved

- Added incremental Governance Audit coverage tracking, safe-boundary checkpoints, and evidence-based incomplete-audit reporting without reducing required coverage.

### Migration notes

- Candidate source only; a complete independent Governance Audit and separate baseline/product adoption remain pending.
- No product configuration, framework pin, Work ID or process record is changed.

## [3.2.0] - 2026-12-03

- Class: MINOR
- Upgrade from: 3.1.0
- Breaking changes: none

### Corrected

- Aligned Requirement Analysis Human Approval Gate names and sequence with Master `SDLC_GOVERNANCE.md` section 21 by distinguishing Human Review Approval (Gate 2), Human Plan Approval (Gate 3) and Human Acceptance (Gate 4).

### Migration notes

- Candidate source only; complete independent Governance Audit and separate baseline/product adoption are pending.
- No product configuration, framework pin, Work ID or process record is changed.

## [3.1.0] - 2026-12-03

- Class: MINOR
- Upgrade from: 3.0.0
- Breaking changes: none

### Added

- Optional approval-bound `sdlc_install.py plan/apply` for installing a versioned local copy from a separate framework Git repository.
- Generated product configuration, exact plan hashes, manifest verification, collision/path protections, repeat-run support and installation provenance.
- Product-owned customization/test preservation during manifest and regression checks, with no weakening of listed-file integrity.
- Single-entry onboarding after installation; offline local framework resolution and existing per-Work-ID pinning remain unchanged.

### Migration notes

- Candidate source only; complete independent Governance Audit and separate baseline/product adoption are pending.
- No changes to existing configuration, Work ID pins, records or required product gates. Existing repositories need no setup migration.
- The installer supports initial installation and same-revision repair/retry, not upgrades. Revision changes retain the separate approved upgrade route under section 46.

## [3.0.0] - 2026-12-03

- Class: MAJOR
- Upgrade from: 2.0.0
- Breaking changes: framework maintenance authority now has an explicit optional DIRECT_EDIT exception to intermediate amendment gates; adopters must decide whether to adopt these revised Master controls

### Added

- Framework-only DIRECT_EDIT/GOVERNED route selection, the Framework Direct Edit entry bundle and framework maintenance instruction.
- Direct candidate editing before bootstrap without intermediate formal stages/records; full independent Audit and a bounded authorized direct-correction/re-audit loop.
- Read-only `sdlc_policy.py route` guidance and validation of complete Audit, explicit adoption and product isolation.
- Optional DIRECT_EDIT Audit payload bindings for the actual request/scope and distinct editor.

### Migration notes

- This is candidate framework source, not an approved or adopted release. Run a complete Governance Audit and separately adopt the exact Master baseline before product use.
- No record/configuration migration or automatic pin update. Existing product Work IDs remain on their original version; the previous MAJOR (2) remains supported.
- GOVERNED and all product execution gates remain unchanged. Direct maintenance adds no mechanism group or core artifact count.

## [2.4.0] - 2026-12-02

- Class: MINOR
- Upgrade from: 2.0.0
- Breaking changes: none

### Added

- Framework versioning rules, this changelog and a `compatibility` block in `docs/ai/FRAMEWORK_MANIFEST.json`.
- Optional `framework` pin (`version`, `manifest_sha256`) in `docs/ai/config/sdlc-project.json`.
- Per-Work-ID framework pinning through the optional `payload.framework` field of the first attempt record, and the mandatory floor control F15.
- `scripts/sdlc_upgrade.py`: read-only upgrade planning, compatibility checks and pinned-definition resolution.
- `scripts/sdlc_regression.py` and `.github/workflows/sdlc-framework-checks.yml`: automated governance regression.
- Compatibility fixtures under `scripts/tests/fixtures/compat/`.
- `scripts/sdlc_metrics.py`: advisory product process metrics, governance amendment analytics and Framework Improvement Proposal triage.
- Optional record payload fields `framework`, `execution_profile`, `entry_type` and `change_tier`.

### Migration notes

- No action is needed for existing records or configuration. Records without `payload.framework` are pinned by derivation (§46.4).
- To record the adopted version, add the `framework` block proposed by `python scripts/sdlc_onboarding.py propose-config` after the Human Framework Upgrade Adoption.

## [2.3.0] - 2026-12-02

- Class: MINOR
- Upgrade from: 2.0.0
- Breaking changes: none

### Added

- Complete product lifecycle: Architecture and Security Design, Release and Deployment, and Production Operations mechanisms, Gates 5–9, entry types and floor controls F11–F14.

## [2.2.0] - 2026-12-02

- Class: MINOR
- Upgrade from: 2.0.0
- Breaking changes: none

### Added

- Central policy `docs/ai/policy/sdlc-policy.json`, execution profiles, investigation triage, governance amendment tiers and Orchestrator modules.

## [2.1.0] - 2026-12-02

- Class: MINOR
- Upgrade from: 2.0.0
- Breaking changes: none

### Added

- Common evidence schema `sdlc-evidence/1`, `scripts/sdlc_evidence.py`, evidence inheritance, staleness and duplicate-finding detection, and resume and status views.

## [2.0.0] - 2026-12-02

- Class: MAJOR
- Upgrade from: 2.0.0
- Breaking changes: framework and product configuration separated into docs/ai/config/sdlc-project.json; framework manifest introduced

### Added

- Repository Onboarding mechanism, capability discovery, consolidated onboarding report, framework manifest, Quickstart and installation guides.
