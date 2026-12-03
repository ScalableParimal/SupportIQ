# SDLC Framework Quickstart

This framework has one entry point for onboarding: the **Repository Onboarding**
agent. You do not need to open or choose between the other agent definitions.

## 1. Install

Keep the framework source in a separate repository. Ask Copilot to install it
from your selected local framework checkout into this product repository,
review one exact file/configuration plan, and approve it. The installer copies
the selected version and creates missing configuration automatically; no
manual file selection or multi-root workspace is required. See the two-command
procedure in [INSTALL.md](./INSTALL.md). Manual copying remains an alternative.

Installation is not adoption. The source repository's Audit/decisions do not
replace this product's gates. After installation, select the product-local
Repository Onboarding agent (refresh customizations if needed); all later
framework commands run from the product repository without the source checkout.

## 2. See where the repository stands

In VS Code Copilot Chat, select the **Repository Onboarding** agent and ask:

> Onboard this repository.

Or run the same read-only assessment in a terminal:

```powershell
python scripts/sdlc_onboarding.py report
```

The report shows:

- the repository capability profile: identity, tooling, detected stacks, CI,
  baseline files, project instructions and requirement sources
- the onboarding gates G1–G10 and the status of each gate
- the current gate, who acts next and the single next permitted action
- copy-ready drafts of any human decision that is due, such as the first-use
  bootstrap authorization

## 3. Move through the gates

| Gate | What happens | Who |
|---|---|---|
| G1 | Framework files match `docs/ai/FRAMEWORK_MANIFEST.json` | You |
| G2 | Project configuration is valid and matches the Git origin | You approve the exact file |
| G3 | First-use governance bootstrap is authorized | You post the decision |
| G4 | Complete Governance Audit returns `CONSISTENT` | SDLC Governance Audit (Remediation if not) |
| G5 | Master baseline is adopted | You |
| G6 | Product persistence root is adopted | You |
| G7 | Portability Assessment is completed | SDLC Portability Assessment |
| G8 | Every possible blocker has a recorded decision | You |
| G9 | Repository Baseline Setup Phase 1 is completed | Repository Baseline Setup |
| G10 | Project Instructions Setup Phase 1 is completed | Project Instructions Setup |

At each agent gate, the Repository Onboarding agent prepares the Request and
asks you for a stage-start. It invokes that one stage only after you give the
stage-start, then reassesses and reports. It never approves, adopts, decides
blockers, posts comments, commits or pushes for you.

When the outcome is `ONBOARDING COMPLETE`, start product work with
**Requirement Analysis**, usually through the **SDLC Process Orchestrator**.

## 4. Check status or resume at any time

```powershell
python scripts/sdlc_evidence.py status
python scripts/sdlc_evidence.py resume --work-id <work-id>
```

`status` summarizes every Work ID. `resume` shows one Work ID's incomplete
attempts, open human gates, leftover partial files, competing results, each
result's currency (`CURRENT`, `STALE`, `SUPERSEDED`, `UNVERIFIABLE`), possible
duplicate findings and the suggested next action. Evidence that is still
`CURRENT` does not need to be collected again. The output is advisory: the
resuming agent still validates authority and preconditions and asks you for
the stage-start.

## 5. Choose an execution profile

Small changes do not need the full ceremony. Every work item runs under one
profile from `docs/ai/policy/sdlc-policy.json`:

| Profile | When | What changes |
|---|---|---|
| `STANDARD` | Default, and anything risky | Full lifecycle, one stage-start per process |
| `STREAMLINED` | Small change, no escalation trigger | Same stages and gates; short-form artifacts, one stage-start for up to three consecutive processes, one message may give both Review and Plan Approval |
| `MINIMAL` | Docs-only or test-only change under a current approved Requirement | Starts at Implementation Planning; same levers as `STREAMLINED` |

```powershell
python scripts/sdlc_policy.py classify --git-diff main
```

The agent proposes the profile. It applies only after you confirm it. Risk
triggers (security, data, interface, dependency, infrastructure, Requirement
change, severe findings, size) escalate it automatically. Moving to a lighter
profile always needs your decision. No profile removes a human gate,
verification, review or the finding route.

On the GOVERNED framework-change route, changes are tiered the same way (`python scripts/sdlc_policy.py tier
<paths>`): T0 editorial and T1 normative non-Master changes end with a scoped
Audit, and any Master change (T2) keeps the full route.

### Choose a framework-change route

For improvements to framework definitions, use **Framework Direct Edit** or
ask Copilot to improve the framework. The framework maintenance instruction
asks for DIRECT_EDIT or GOVERNED unless you already selected one.

- **DIRECT_EDIT**: investigate, edit framework sources, test, then a distinct
  complete Governance Audit. No intermediate amendment gates, formal records
  or bootstrap are required for editing. You may bootstrap and start the
  Audit after the candidate edits. Once the correction loop is authorized,
  in-scope audit findings are corrected directly and full independent Audits
  repeat until CONSISTENT; missing authority or non-progress stops the loop.
- **GOVERNED**: the existing investigation, corrective proposal/approval,
  application, independent verification/review and tiered Audit route.

```powershell
python scripts/sdlc_policy.py route --route DIRECT_EDIT docs/ai/sdlc/SDLC_GOVERNANCE.md
```

This command only reports route/scope guidance. Product changes cannot use
DIRECT_EDIT. A deferred Audit leaves CANDIDATE - AUDIT PENDING. After
CONSISTENT, separate baseline/upgrade adoption remains required, and existing
Work IDs keep their pins. No commit, push, deployment or adoption is implied.

## 6. Follow the product lifecycle from your current stage

The lifecycle runs from requirement to production operation
(`SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §45). Every work item has an entry
type, and every change gets a Security and Privacy Screening (NONE, LIGHT or
FULL) in Requirement Analysis:

| Entry type | Starts at | Profiles | Typical use |
|---|---|---|---|
| `NEW_PRODUCT` | Requirement Analysis | `STANDARD` | A new product |
| `CHANGE` | Requirement Analysis (Planning under `MINIMAL`) | Any | Any change to an existing product |
| `OPERATIONAL_INCIDENT` | Incident Intake | `STANDARD`, `STREAMLINED` | A production problem; the fix continues as a `CHANGE` |
| `RETIREMENT` | Retirement Planning | `STANDARD` | Decommissioning a product or capability |

```powershell
python scripts/sdlc_policy.py entry --type CHANGE --profile STANDARD --condition release-required
```

The output lists the remaining stages, the human gates and where the work item
completes. Conditional stages:

- **Architecture and Security Design**: when the screening is FULL or the
  analysis records `asd-required`; needs your Architecture and Security Approval.
- **Release and Deployment**: after Commit/Push, unless you record
  NO RELEASE NEEDED. You run each deployment, or authorize the AI for a named
  non-production environment. Production always needs your Production
  Deployment Authorization. Each deployment and rollback needs its own stage-start.
- **Production Operations**: operational readiness and your Operational
  Acceptance complete the work item; incidents, post-release reviews and
  retirement follow the same route.

Define your environments in `docs/ai/config/sdlc-project.json` `environments`
(see the template).

## 7. Upgrade the framework safely

Every Work ID keeps the framework version it started with. Work in progress is
never migrated, so upgrading never disturbs it.

```powershell
python scripts/sdlc_upgrade.py plan --candidate <path to new framework copy>
python scripts/sdlc_upgrade.py check --candidate <path to new framework copy>
```

`plan` lists added, changed and removed framework files, the version class,
breaking changes from `docs/ai/CHANGELOG.md` and the Work IDs that stay on
their pinned version. Copy the new framework, run `manifest` and
`sdlc_regression.py run`, then record your Framework Upgrade Adoption. See
[INSTALL.md](./INSTALL.md#upgrading-the-framework).

## 8. Measure and improve

```powershell
python scripts/sdlc_metrics.py product
python scripts/sdlc_metrics.py feedback template --work-id <new-work-id>
```

Metrics are advisory and on demand; they never gate work and never count
persons. When the framework itself slows you down, raise a Framework
Improvement Proposal. It is triaged separately and never blocks product work.

## Commands

| Command | Purpose |
|---|---|
| `python <source-checkout>\scripts\sdlc_install.py --repository <product-root> plan` | Exact initial installation/configuration proposal and approval hash; no writes |
| `python <source-checkout>\scripts\sdlc_install.py --repository <product-root> apply --approve-plan <sha256>` | Only the Human-reviewed installation; never upgrades or adopts |
| `python scripts/sdlc_onboarding.py discover` | Capability profile (JSON) |
| `python scripts/sdlc_onboarding.py assess` | Gate assessment (JSON) |
| `python scripts/sdlc_onboarding.py report` | Consolidated onboarding report (Markdown) |
| `python scripts/sdlc_onboarding.py propose-config` | Proposed `sdlc-project.json` from the Git origin |
| `python scripts/sdlc_onboarding.py manifest` | Verify framework files against the manifest |
| `python scripts/sdlc_evidence.py status` | Execution position of every Work ID |
| `python scripts/sdlc_evidence.py resume --work-id <id>` | Resume inventory and next action for one Work ID |
| `python scripts/sdlc_evidence.py stale` | Evidence and results whose inputs changed |
| `python scripts/sdlc_evidence.py duplicates` | Advisory duplicate-finding candidates across reports |
| `python scripts/sdlc_evidence.py validate <record>` | Structural check of one evidence record |
| `python scripts/sdlc_evidence.py discover` | All discovered records (JSON) |
| `python scripts/sdlc_policy.py validate` | Check the central policy keeps every mandatory control |
| `python scripts/sdlc_policy.py classify [paths] [--git-diff <base>]` | Proposed execution profile and escalation triggers |
| `python scripts/sdlc_policy.py tier [paths] [--editorial]` | Proposed governance change tier (T0, T1, T2) |
| `python scripts/sdlc_policy.py next --profile <P> --after <process>` | Next permitted step and chainable processes |
| `python scripts/sdlc_policy.py entry --type <TYPE> --profile <P> [--condition c]` | Lifecycle stages, human gates and completion point for an entry type |
| `python scripts/sdlc_policy.py chain --profile <P> <process> ...` | Check a proposed chained stage-start |
| `python scripts/sdlc_policy.py explain` | Readable summary of the policy (Markdown) |
| `python scripts/sdlc_upgrade.py plan --candidate <path>` | Upgrade plan to a candidate framework copy (JSON) |
| `python scripts/sdlc_upgrade.py check [--candidate <path>]` | Configuration and record schema compatibility |
| `python scripts/sdlc_upgrade.py current-pin` | Framework pin to record on a new Work ID |
| `python scripts/sdlc_upgrade.py pinned --work-id <id>` | Framework pin of an existing Work ID |
| `python scripts/sdlc_upgrade.py show --work-id <id> --path <file>` | A framework file as pinned for that Work ID |
| `python scripts/sdlc_regression.py run [--format json]` | Advisory governance regression checks |
| `python scripts/sdlc_metrics.py product [--work-id <id>]` | Advisory product process metrics |
| `python scripts/sdlc_metrics.py amendments` | Governance amendment analytics |
| `python scripts/sdlc_metrics.py feedback list` | Framework Improvement Proposals and triage state |
| `python scripts/sdlc_metrics.py feedback triage --work-id <id>` | Proposed tier and version class for a proposal |
| `python scripts/sdlc_metrics.py feedback template --work-id <id>` | Record skeletons for a new proposal |

Add `--repository <path>` before the command to assess another checkout. All
commands are read-only except `manifest --write`, which is for framework
maintainers, and the separately approved installer `apply`.

The governing rules are in `docs/ai/sdlc/` (see `SDLC_GOVERNANCE.md` §3 and
`SDLC_ARTIFACT_GOVERNANCE.md` §3.9, §40 and §41).
