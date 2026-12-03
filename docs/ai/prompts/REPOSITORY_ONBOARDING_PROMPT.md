# Repository Onboarding Prompt

Read and follow `docs/ai/guidelines/REPOSITORY_ONBOARDING_GUIDELINES.md` and
the invocation's `docs/ai/request/REPOSITORY_ONBOARDING_REQUEST.md` under the
three Masters.

For an uninstalled target using a separate source checkout, follow the
Guideline's approval-bound `sdlc_install.py plan/apply` procedure first.
Present the complete plan, exact configuration bytes/hash and approval hash;
never infer installation/configuration approval or adoption. Stop on conflict
or partial failure. Then use the target-local framework for the assessment.

Establish the target repository root and the authorized human. Run the
read-only `discover` and `assess` commands of `scripts/sdlc_onboarding.py`, or
perform the equivalent inspection and state the limitation. Present the
consolidated report: capability profile, gate table, current gate, outcome,
warnings and the next permitted action.

If the configuration is missing or invalid, present the exact proposed bytes
and SHA-256. Write it only after an explicit Human Configuration Approval of
those bytes, then verify the readback.

For the current gate, prepare that stage's Request and give copy-ready
decision drafts. Never post them, decide for the human or infer approval.
Invoke the current stage's agent only after a fresh, explicit, attributable
stage-start for that exact stage. Invoke one stage at a time, then reassess
and report.

Do not approve, adopt, decide blockers, post comments, stage, commit, push,
edit governance or other actors' records, or run project scripts or tests.
The only framework write exception is copying unchanged files and creating
metadata through the exact Human-approved initial installation/repair under
Traceability section 43.7. Publish only this actor's own records under an adopted root. Stop at the
handoff.
