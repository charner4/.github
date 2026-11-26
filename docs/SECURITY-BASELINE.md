# Security baseline for every repository

| Control | How | Free on private? |
|---|---|---|
| Actions pinned by full commit SHA (+ `# vX.Y.Z` comment) | all workflows; Dependabot bumps them | yes |
| Least privilege | `permissions: {}` at top, per-job grants (`contents: read`) | yes |
| No `pull_request_target`, no `persist-credentials` | zizmor + actionlint enforce | yes |
| Hash-pinned dependencies | `pip-compile --generate-hashes`; CI installs with `--require-hashes` | yes |
| Egress control in CI | tests run under `unshare --net` (loopback only); Harden-Runner on public repos | yes (Harden-Runner: public only) |
| Secret scanning | gitleaks pre-commit hook + CI over full history | yes (GitHub secret scanning: public only / paid) |
| SAST | ruff `S` rules, bandit, Semgrep CE | yes (CodeQL: public only / paid) |
| Dependency vulns | pip-audit in CI, Dependabot alerts + security updates | yes |
| Dependency review on PRs | `dependency-review-action` | public only (private needs GitHub Code Security) |
| Supply-chain posture | OpenSSF Scorecard (published for public, artifact-only for private) | yes |
| Release integrity | release-please tags; signed commits/tags | yes (enforcement needs Pro on private) |
| Branch protection / rulesets | require PR + green CI + signed commits | public only (private needs Pro) |

## Manual settings to turn on after pushing (free)
1. Settings → Code security: **Dependabot alerts** and **Dependabot security updates** on; **Private vulnerability reporting** on (public repos).
2. Settings → Actions → General: **Allow charner4 actions and reusable workflows, and select non-charner4 actions** limited to: `actions/*`, `github/codeql-action/*`, `googleapis/release-please-action@*`, `ossf/scorecard-action@*`, `step-security/harden-runner@*`, `actions/dependency-review-action@*`; **Require actions to be pinned to a full-length commit SHA** on; Workflow permissions **Read repository contents**; *Allow GitHub Actions to create and approve pull requests* **on only for repos using release-please**.
3. Settings → Actions → General → Fork pull request workflows: require approval for all outside collaborators.
4. Account → Settings → Password and authentication: 2FA with a passkey/security key; SSH signing key + Vigilant mode.
5. Public repos: Settings → Rules → Rulesets: protect `main` (require PR, status checks `test`, `security`, signed commits, block force-push and deletion).

## Private shared library access (harner-lib)
Consumers fetch the pinned harner-lib commit with a **read-only deploy key** per
consumer repo (public half on harner-lib → Settings → Deploy keys, private half
as the consumer's `HARNER_LIB_DEPLOY_KEY` Actions secret). A read-only
fine-grained PAT in `HARNER_LIB_TOKEN` also works as a fallback. To revoke a
consumer, delete its deploy key on harner-lib. Rotate keys yearly.
