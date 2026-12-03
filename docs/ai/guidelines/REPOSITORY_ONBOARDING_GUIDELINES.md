# Repository Onboarding Guidelines

## 1. Purpose and authority

Repository Onboarding is a separately reported mechanism under the three
Master Governance documents. It is the single human-invoked entry point for
adopting the framework in a repository. It is not part of the 52-core catalog,
a product Requirement or Plan, a finding disposition, an Audit, or an approval
authority. The Guideline, Prompt, Request, Skill and Agent have distinct roles
under the Masters.

The mechanism exists so that a human can onboard a repository without
navigating the individual onboarding agent definitions. It discovers
repository capabilities, assesses onboarding progress against the governed
order in `SDLC_GOVERNANCE.md` section 3, produces one consolidated report, and
prepares the next stage. It does not replace, weaken or bypass any stage,
gate, approval or precondition. Each onboarding-stage actor keeps its own
Guideline, rules and precondition checks.

## 1.1 Automated installation from a separate source repository

The framework's source may live in another Git repository. For first setup,
use `scripts/sdlc_install.py` from that explicitly selected checkout under
Traceability section 43.7. Plan is read-only and discovers product identity
from the target origin. Present the full file/configuration plan and hash,
explain that approval covers exact unchanged-file installation and any
new configuration, and obtain the Human's explicit approval. Then apply the
same plan hash. A stale plan, path conflict, invalid source, different
installed version or partial failure stops; never infer new approval,
overwrite a file or automatically upgrade.

The installer creates only missing approved files and product-owned metadata.
It never copies the source's product configuration, pins, requirements,
instructions, records or product code; existing target configuration and
non-conflicting customizations/tests remain intact. It may run before root
adoption because it installs source files, not formal process records.
`INSTALLED - ONBOARDING PENDING` leads back to the ordinary G1-G10 assessment;
it is not bootstrap, Audit, baseline/root adoption or commit permission.
Use installed definitions in the product workspace, not live external ones.
Refresh Copilot customization discovery if necessary and stop on ambiguous
agent identity. Manual copying remains supported.

## 2. Onboarding order

The assessment evaluates these gates in order. A gate is never treated as
satisfied because a later gate shows evidence.

| Gate | Stage | Actor or decider |
|---|---|---|
| G1 | Framework installed and intact against `docs/ai/FRAMEWORK_MANIFEST.json` | Human installer |
| G2 | Valid project configuration `docs/ai/config/sdlc-project.json` | Human, through Human Configuration Approval |
| G3 | First-use governance bootstrap authorization | Human |
| G4 | Complete Governance Audit with `CONSISTENT` result | SDLC Governance Audit; SDLC Governance Remediation when not consistent |
| G5 | Master-baseline adoption | Human |
| G6 | Product persistence-root adoption | Human |
| G7 | Portability Assessment | SDLC Portability Assessment |
| G8 | Human blocker dispositions | Human |
| G9 | Repository Baseline Setup Phase 1 | Repository Baseline Setup |
| G10 | Project Instructions Setup Phase 1 | Project Instructions Setup |

Gate statuses are `EVIDENCE PRESENT`, `ATTENTION REQUIRED`,
`HUMAN DECISION PENDING`, `NOT STARTED` and `WAITING ON PREDECESSOR`.
Assessment outcomes are `ONBOARDING COMPLETE`, `STAGE PENDING`,
`HUMAN DECISION PENDING` and `ATTENTION REQUIRED`. Detected evidence is
advisory. It is not validation, approval, adoption or a stage-start, and the
stage actor re-checks its own preconditions. `ONBOARDING COMPLETE` means only
that the evidence needed before the first Requirement Analysis was found.

## 3. Capability discovery and assessment

Use `python scripts/sdlc_onboarding.py --repository <root> discover`,
`assess` and `report`. These commands are read-only. They report Git identity,
origin, HEAD, branch, worktree cleanliness, tooling, Master fingerprints,
manifest integrity, configuration status, detected stacks, CI definitions,
baseline files, project instructions and requirement sources. The actor may
also run read-only Git and hash commands. It must not run project scripts,
builds, tests, hooks or package managers.

When the tool is unavailable, perform the equivalent inspection manually and
state the limitation. Distinguish observed facts from inferences, such as the
detected stack.

## 4. Project configuration

Product identity belongs in `docs/ai/config/sdlc-project.json`, not in
framework files (see `SDLC_ARTIFACT_GOVERNANCE.md` section 40). When the file
is missing or invalid, generate a proposal with `propose-config`. Present the
exact bytes, path and SHA-256. Write the file only after an explicit,
attributable Human Configuration Approval that binds those exact bytes and
hash, then verify the readback hash. Do not change an existing valid
configuration without the same approval.

## 5. Stage preparation and invocation

For the current gate, the actor may prepare the next stage's Request using
discovered evidence and give copy-ready text for any human decision. The text
must be marked as a draft for the human to review and post. The actor must
not post it.

The actor may invoke the agent for the current stage only after a fresh,
explicit, attributable human stage-start for that exact stage in the current
conversation. It invokes one stage at a time and never chains stages. After
the stage returns, re-run the assessment and report the result before asking
for the next stage-start. A stage-start is not an approval of that stage's
outputs.

## 6. Prohibitions

The actor must not decide portability blockers, classify baseline files,
approve any artifact, adopt a root or Master baseline, accept findings, post
GitHub comments, stage, commit, push, change remote settings, edit governance
documents, edit another actor's records, or execute project scripts or tests.
It may write only the approved project configuration and its own records,
except for the exact Human-approved initial unchanged-file installation or
same-revision repair and metadata creation under section 43.7. This exception
does not permit editing framework definitions, source-repository writes or
updates to existing product pins/records.

## 7. Records

Before the governance bootstrap and product-root adoption, report in
conversation only and publish nothing. After the product root is adopted, the
actor may publish its own report under a reserved
`repository-onboarding-<uuid-v4>` Work ID, following
`SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` section 30.1.

## 8. Output

Return the capability profile, the gate table, the current gate, the outcome,
warnings and limitations, prepared Requests or copy-ready decision drafts, any
records published, and the single next permitted action. Stop at the handoff.
