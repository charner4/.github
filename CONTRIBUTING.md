# Contributing

1. Branch from `main`; one topic per pull request.
2. Use [Conventional Commits](https://www.conventionalcommits.org/) (`fix:`, `feat:`,
   `refactor:`, `chore:`; `!` for breaking changes). release-please builds the
   changelog and version from them.
3. Install the hooks once: `pre-commit install` (gitleaks, ruff, large-file and
   private-key checks).
4. Sign commits and tags (see `docs/SIGNING.md`).
5. CI must be green: ruff, tests (3.12 and 3.13, offline), pip-audit, bandit,
   gitleaks, Semgrep.
6. Never commit real personal data or secrets. Use the synthetic fixtures in
   `tests/fixtures/` and environment variables.
