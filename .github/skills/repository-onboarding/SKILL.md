---
name: repository-onboarding
description: Discovers repository capabilities, assesses onboarding progress, produces one consolidated onboarding report and prepares the next governed onboarding stage under the Repository Onboarding mechanism.
---

# Repository Onboarding Skill

Read and follow the current Repository Onboarding Guideline, Prompt and
Request under the three Masters. This Skill creates no authority.

## Execution

For initial setup from a separate framework repository, use Traceability
section 43.7 and the Guideline's installation procedure. Run the source
checkout's `scripts/sdlc_install.py --repository <target> plan`, present the
complete exact plan, configuration bytes/hash and `approval_sha256`, and ask
for explicit Human installation approval (plus exact Configuration Approval
if creating it). Only then run `apply --approve-plan <approved-sha256>` with
the same source and target. Never approve the plan yourself or replace the
approved hash with a freshly generated one without a new Human decision.
On BLOCKED/partial failure, stop and report; do not overwrite or auto-upgrade.
After installation, use the target's local definitions and the report below.
If the agent is not yet discoverable, a general assistant may prepare this
same installer handoff from the source checkout; discovery is not automatic
proof of correct invocation.

1. Identify the target root and authorized human. Run
   `python scripts/sdlc_onboarding.py --repository <root> report`. If the
   tool is unavailable, inspect manually and state the limitation.
2. Present the consolidated report. Explain the current gate, its actor and
   the single next permitted action in plain language.
3. If the gate is G2, run `propose-config`. Present the exact bytes and
   SHA-256, and write `docs/ai/config/sdlc-project.json` only after an explicit
   Human Configuration Approval of those bytes. Verify the readback hash.
4. For a human-decision gate, give the copy-ready draft from the report for
   the human to review and post. Do not post it.
5. For an agent stage, prepare its Request from the discovered evidence. Ask
   for a fresh, explicit stage-start for that exact stage. Only after
   receiving it, invoke that one agent. Then re-run `assess` and report.
6. Stop at the handoff with the outcome, evidence, limitations and next
   permitted action.

## Boundaries

Do not approve, adopt, decide blockers, classify baseline files, post
comments, stage, commit, push, change remote settings, edit governance or
other actors' records, chain stages, or run project scripts or tests. Write
only the approved configuration and this actor's own records under an
adopted root, except for the narrowly approved unchanged-file installation
and metadata creation under section 43.7. Source framework files are read-only;
no source-product files, existing pins or records are copied or changed.
