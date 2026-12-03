# SDLC Framework Installation

## Prerequisites

- Git, with the repository cloned to a local fixed drive and an `origin` remote
  on GitHub
- CPython 3.14 on Windows, the validated runtime for the governance record
  helper (`SDLC_ARTIFACT_GOVERNANCE.md` §39); the onboarding report runs on
  other Python 3 versions but flags the helper as unsupported
- GitHub CLI (`gh`), authenticated, for human decisions recorded as issue
  comments
- VS Code with GitHub Copilot Chat and custom agents/skills enabled

## Recommended: automated installation from a separate repository

Keep the framework's source in its own GitHub repository and clone the
selected version once to a local directory. Open your product Git repository
in VS Code; it must already have its own GitHub `origin`. No multi-root
workspace, Git submodule, symlink or agent-by-agent setup is needed.

Ask Copilot:

> Install the SDLC framework from my selected local framework checkout into
> this product repository. Show the exact installation/configuration plan,
> obtain my approval, then install and guide me through Repository Onboarding.

Before installation the product cannot discover agents it does not yet have.
A general Copilot assistant can run the source checkout's installer; after
installation select the target-local **Repository Onboarding** agent. Refresh
the workspace/customizations or start a fresh session if it is not discovered.
Stop if duplicate agent names make the source identity ambiguous.

Alternatively, from the product repository run these two commands (replace
the checkout path and use the hash of the complete plan you reviewed):

```powershell
python "C:\SDLC-Framework\scripts\sdlc_install.py" --repository "." plan
python "C:\SDLC-Framework\scripts\sdlc_install.py" --repository "." apply --approve-plan <reviewed-plan-sha256>
```

The first command writes nothing. It shows the framework version and every
file/hash, source and product identities, any new configuration's exact UTF-8
content/hash, preserved files and the approval SHA-256. Approving that complete
plan authorizes installation and, if present, the exact new configuration.
Never automatically pass the freshly generated hash to `apply` without Human
review and approval.

Apply copies only the framework manifest and its listed files and creates
missing approved configuration plus `docs/ai/config/sdlc-installation.json`.
It verifies source integrity and readback, rejects stale approval, path
escapes, junctions/symlinks and conflicting files, and preserves existing
configuration/pins, instructions, product files and records. Pre-existing
non-manifest product customizations/tests remain product-owned and are
excluded from framework-only regression checks; no listed file is exempt.
The receipt is provenance, not adoption or a process record.

The result is **INSTALLED - ONBOARDING PENDING**. Commit only with separate
permission, then continue with [QUICKSTART.md](./QUICKSTART.md). Installation
does not approve/adopt the framework or satisfy G3-G10. Initial configuration
does not record an adopted framework pin. Every product establishes its own
Audit, baseline and roots; source-repository assurance is not transferred.

After installation, use the product repository alone for development, status
and resume. Definitions are local; there is no automatic pull or network
dependency for reading them. GitHub-backed decisions still require GitHub
access. Existing Work IDs resolve their own committed definitions from the
product's Git history, independent of future source changes.

Repeating installation of the same manifest is a no-op or an approved repair
of missing files. Another revision is **not** automatically installed:
use the separate upgrade route below. Manual installation remains supported.

## Manual alternative: 1. Copy the framework

Copy every file listed in `docs/ai/FRAMEWORK_MANIFEST.json` from the source
framework repository into the same paths in the target repository:

- `docs/ai/sdlc/`: the three Master governance documents
- `docs/ai/guidelines/`, `docs/ai/prompts/`, `docs/ai/request/`,
  `docs/ai/contracts/`, `docs/ai/policy/`, `docs/ai/orchestrator/`
- `docs/ai/config/sdlc-project.template.json`, `docs/ai/QUICKSTART.md`,
  `docs/ai/INSTALL.md`, `docs/ai/CHANGELOG.md`, `docs/ai/FRAMEWORK_MANIFEST.json`
- `.github/agents/*.agent.md`, `.github/skills/*/SKILL.md` and
  `.github/workflows/sdlc-framework-checks.yml`
- `.github/instructions/framework-maintenance.instructions.md`
- `scripts/governance_records.py`, `scripts/sdlc_onboarding.py`,
  `scripts/sdlc_evidence.py`, `scripts/sdlc_policy.py`,
  `scripts/sdlc_upgrade.py`, `scripts/sdlc_regression.py`,
  `scripts/sdlc_metrics.py`, `scripts/sdlc_install.py` and `scripts/tests/` (including
  `scripts/tests/fixtures/compat/`)

Do not copy `docs/ai/config/sdlc-project.json`,
`docs/ai/config/sdlc-installation.json`, `docs/sdlc-records/` or any
product files from the source repository. They belong to that product.

## 2. Verify the copy

```powershell
python scripts/sdlc_onboarding.py manifest
```

The command must report `"valid": true`, with no missing, changed or unlisted
framework files. Framework maintenance uses an explicit DIRECT_EDIT or
GOVERNED source change set under Master section 47, never a product change
set. A dirty candidate copy is not an adopted product framework revision.

## 3. Create the project configuration

```powershell
python scripts/sdlc_onboarding.py propose-config
```

Review the proposal, adjust `project.name`, `local_state_namespace` or
`requirements.source_directory` if needed, and save it as
`docs/ai/config/sdlc-project.json`. Alternatively, let the Repository
Onboarding agent present it and write it after your explicit approval of the
exact content. The file must match the `origin` repository and contain no
placeholders.

Before your first release, add the optional `environments` list in promotion
order (each entry has a unique `name` and a `kind` of `production` or
`non-production`), as shown in `docs/ai/config/sdlc-project.template.json`.

## 4. Optional: run the framework tests

```powershell
$env:SDLC_GOVERNANCE_TEST_ROOT = Join-Path $env:TEMP 'sdlc-gov-fixtures'
New-Item -ItemType Directory -Force $env:SDLC_GOVERNANCE_TEST_ROOT | Out-Null
python -B -m unittest discover -s scripts\tests -p "test_*.py"
```

## 5. Commit and onboard

Commit the framework files and the configuration, then continue with
[QUICKSTART.md](./QUICKSTART.md).

## Upgrading the framework

An upgrade follows `SDLC_TRACEABILITY_AND_CHANGE_CONTROL.md` §46.5. Existing
Work IDs keep their pinned framework version and are never migrated.

1. Plan: `python scripts/sdlc_upgrade.py plan --candidate <new framework copy>`.
   Read the version class and breaking changes in `docs/ai/CHANGELOG.md`.
2. Check compatibility:
   `python scripts/sdlc_upgrade.py check --candidate <new framework copy>`.
   The supported window is the current and the previous MAJOR version.
3. Copy the framework files as in step 1 above, on a branch.
   If automated installation metadata is present, include its separately
   approved new manifest binding in this upgrade change set; never use
   initial-install permission as upgrade approval.
4. Verify: `python scripts/sdlc_onboarding.py manifest` and
   `python scripts/sdlc_regression.py run`.
5. Record your Framework Upgrade Adoption decision for the exact manifest.
6. Commit. New Work IDs use the new version; in-flight Work IDs continue on
   their pin (`python scripts/sdlc_upgrade.py pinned --work-id <id>`).

Optionally add the `framework` pin to `docs/ai/config/sdlc-project.json`
(`python scripts/sdlc_onboarding.py propose-config` shows it).

## Maintaining the framework (source repository only)

Choose DIRECT_EDIT or GOVERNED for each framework-maintenance request under
Master section 47. DIRECT_EDIT permits candidate editing before bootstrap,
but requires a complete independent Audit before separate adoption. Product
upgrade and existing Work-ID pin protections remain unchanged.

Include `.github/instructions/framework-maintenance.instructions.md` when
installing the framework; it provides the framework-only route-selection
entry. The Framework Direct Edit Agent/Skill and Guideline/Prompt/Request are
included in the ordinary agent/skill and docs copy lists. Customization
discovery is harness-dependent; use a fresh session if the new entry is not
yet discovered.

When preparing a candidate framework change, add a `docs/ai/CHANGELOG.md` entry with
the version class, the upgrade-from version and the breaking changes, then
regenerate the manifest:

```powershell
python scripts/sdlc_onboarding.py manifest --write --framework-version <version>
```
