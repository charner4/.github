# charner4/.github

Shared GitHub configuration for every `charner4` repository.

- **Reusable workflows** (`.github/workflows/`): `python-ci.yml` (ruff, mypy, pytest on 3.12/3.13 with network egress blocked, optional Node tests), `security.yml` (gitleaks over full history, pip-audit on hash-pinned lockfiles, bandit, Semgrep CE by image digest), `release-please.yml`.
- **Self checks**: actionlint, zizmor, gitleaks, dependency review, OpenSSF Scorecard (this repo is public, so Harden-Runner, Scorecard publishing and code scanning are free here).
- **Default community files**: issue forms, PR template, SECURITY.md, CONTRIBUTING.md.
- **Docs**: `docs/SECURITY-BASELINE.md` (what every repo gets, and what needs a paid plan), `docs/SIGNING.md`.
- **workflow-templates/**: the caller workflows each repo copies, which pin these reusable workflows by full commit SHA.

Callers reference a reusable workflow like this (always a full SHA, never a branch):

```yaml
jobs:
  ci:
    uses: charner4/.github/.github/workflows/python-ci.yml@<40-char-sha> # main
```

This repository holds no secrets and no personal data.
