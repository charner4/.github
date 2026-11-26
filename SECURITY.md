# Security policy

This account's repositories are maintained by one person. Most are private.

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub's private vulnerability
reporting ("Security" tab → "Report a vulnerability"). The noreply commit
address is not monitored. You will get an answer within 7 days.

## Supported versions

Only the latest release of each repository receives fixes.

## What is in place

- Every workflow pins third-party actions by full commit SHA, starts from
  `permissions: {}` and grants each job only what it needs, never uses
  `pull_request_target`, and checks out with `persist-credentials: false`.
- Dependencies are installed from hash-pinned lockfiles (`pip --require-hashes`).
- CI runs gitleaks (full history), bandit, pip-audit, Semgrep CE, ruff and the
  tests with network egress blocked; zizmor and actionlint audit workflows.
- Dependabot (pip + github-actions) with a 7-day cooldown on new releases.
- A pre-commit gitleaks hook blocks secrets before they are committed.
- Secrets come only from environment variables / GitHub Actions secrets;
  personal data (tenants, players, journal, orders) never lives in git.
