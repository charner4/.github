#!/usr/bin/env python3
"""Write the standard hardened GitHub scaffolding into a repo.

usage: scaffold.py REPO_DIR --name NAME --dotgithub-sha SHA [--harner-ref REF]
       [--node-tests DIR] [--mypy PATHS] [--no-format] [--release-type python|simple]
       [--package-name harner] [--version 0.1.0] [--public] [--npm]
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOTGITHUB = HERE.parent / "repos" / ".github"

SHAS = {
    "checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1",
    "scorecard": "23f22cd43608bae7a1f1fa2603d7314dee9538a5 # v2.6.0",
    "upload-artifact": "cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2",
    "dependency-review": "bbc44d14a204704ccc493733616cd1e93a0321ec # v5.0.1",
}
PRECOMMIT = {
    "gitleaks": ("https://github.com/gitleaks/gitleaks", "83d9cd684c87d95d656c1458ef04895a7f1cbd8e", "v8.30.1"),
    "ruff": ("https://github.com/astral-sh/ruff-pre-commit", "9026c9127e153371d7a78dfcb0c45ae2046a3d10", "v0.17.6"),
    "hooks": ("https://github.com/pre-commit/pre-commit-hooks", "3e8a8703264a2f4a69428a0aa4dcb512790b2c8c", "v6.0.0"),
}


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.lstrip("\n"), encoding="utf-8")


def ci_yml(a) -> str:
    ref = f"charner4/.github/.github/workflows/{{wf}}@{a.dotgithub_sha} # main"
    with_lines = []
    if a.harner_ref:
        with_lines.append(f'      harner-ref: "{a.harner_ref}"')
    if a.install_self:
        with_lines.append("      install-self: true")
    if a.node_tests:
        with_lines.append(f'      node-tests: "{a.node_tests}"')
    if a.mypy:
        with_lines.append(f'      mypy-paths: "{a.mypy}"')
    if a.no_format:
        with_lines.append("      ruff-format: false")
    with_block = ("    with:\n" + "\n".join(with_lines) + "\n") if with_lines else ""
    secrets_block = (
        "    secrets:\n      HARNER_LIB_DEPLOY_KEY: ${{ secrets.HARNER_LIB_DEPLOY_KEY }}\n"
        "      HARNER_LIB_TOKEN: ${{ secrets.HARNER_LIB_TOKEN }}\n"
        if a.harner_ref
        else ""
    )
    sec_with = []
    if a.audit_reqs:
        sec_with.append(f'      audit-requirements: "{a.audit_reqs}"')
    if a.bandit_paths:
        sec_with.append(f'      bandit-paths: "{a.bandit_paths}"')
    if a.bandit_config:
        sec_with.append(f'      bandit-config: "{a.bandit_config}"')
    sec_block = ("    with:\n" + "\n".join(sec_with) + "\n") if sec_with else ""
    dep_review = ""
    if a.public:
        dep_review = f"""
  dependency-review:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@{SHAS["checkout"]}
        with:
          persist-credentials: false
      - uses: actions/dependency-review-action@{SHAS["dependency-review"]}
        with:
          fail-on-severity: low
"""
    return f"""
name: ci

on:
  push:
    branches: [main]
  pull_request:
  merge_group:
  schedule:
    - cron: "23 15 * * 1"  # Mondays ~7:23 AM PT: catch new advisories on unchanged code
  workflow_dispatch:

permissions: {{}}

concurrency:
  group: ${{{{ github.workflow }}}}-${{{{ github.ref }}}}
  cancel-in-progress: true

jobs:
  test:
    uses: {ref.format(wf="python-ci.yml")}
    permissions:
      contents: read
{with_block}{secrets_block}
  security:
    uses: {ref.format(wf="security.yml")}
    permissions:
      contents: read
{sec_block}{dep_review}"""


def release_yml(a) -> str:
    return f"""
name: release-please

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions: {{}}

jobs:
  release:
    uses: charner4/.github/.github/workflows/release-please.yml@{a.dotgithub_sha} # main
    permissions:
      contents: write # release tags + GitHub Releases
      pull-requests: write # release PR
"""


def scorecard_yml(a) -> str:
    publish = "true" if a.public else "false"
    upload = ""
    perms_extra = (  # private repos: scorecard reads these via the workflow token
        "      issues: read\n      pull-requests: read\n      checks: read\n"
    )
    if a.public:
        perms_extra = "      security-events: write # SARIF upload (public repo)\n      id-token: write # sign published results\n"
        upload = """      - uses: github/codeql-action/upload-sarif@915412ff23e8b7659517e607487dbeae018f2934 # v4.39.5
        with:
          sarif_file: results.sarif
"""
    note = (
        "# Public repo: results are published and shown in the Security tab."
        if a.public
        else "# Private repo: results are kept as a run artifact (code scanning upload needs a paid plan)."
    )
    return f"""
# OpenSSF Scorecard supply-chain checks.
{note}
name: scorecard

on:
  schedule:
    - cron: "41 14 * * 1"  # Mondays ~6:41 AM PT
  push:
    branches: [main]
  workflow_dispatch:

permissions: {{}}

concurrency:
  group: ${{{{ github.workflow }}}}-${{{{ github.ref }}}}
  cancel-in-progress: true

jobs:
  analysis:
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    permissions:
      contents: read
      actions: read
{perms_extra}    steps:
      - uses: actions/checkout@{SHAS["checkout"]}
        with:
          persist-credentials: false
      - uses: ossf/scorecard-action@{SHAS["scorecard"]}
        with:
          results_file: results.sarif
          results_format: sarif
          publish_results: {publish}
      - uses: actions/upload-artifact@{SHAS["upload-artifact"]}
        with:
          name: scorecard-sarif
          path: results.sarif
          retention-days: 14
{upload}"""


def dependabot_yml(a) -> str:
    npm = ""
    if a.npm:
        npm = """
  - package-ecosystem: npm
    directory: "/"
    schedule:
      interval: weekly
      day: monday
      time: "06:00"
      timezone: America/Los_Angeles
    cooldown:
      default-days: 7
    groups:
      npm-minor-patch:
        update-types: [minor, patch]
"""
    return f"""
# Dependabot: weekly version updates (security updates arrive as soon as
# advisories publish). The 7-day cooldown skips brand-new releases, which is
# when hijacked packages are usually caught and pulled.
version: 2
updates:
  - package-ecosystem: github-actions
    directory: "/"
    schedule:
      interval: weekly
      day: monday
      time: "06:00"
      timezone: America/Los_Angeles
    cooldown:
      default-days: 7
    groups:
      actions:
        patterns: ["*"]
    commit-message:
      prefix: "chore(ci)"

  - package-ecosystem: pip
    directory: "/"
    schedule:
      interval: weekly
      day: monday
      time: "06:00"
      timezone: America/Los_Angeles
    cooldown:
      default-days: 7
    groups:
      pip-minor-patch:
        update-types: [minor, patch]
    commit-message:
      prefix: "fix(deps)"
      prefix-development: "chore(deps)"
{npm}"""


def precommit_yaml(a) -> str:
    g, r, h = PRECOMMIT["gitleaks"], PRECOMMIT["ruff"], PRECOMMIT["hooks"]
    fmt = "      - id: ruff-format\n" if not a.no_format else ""
    return f"""
# pip install pre-commit && pre-commit install
# Revs are full commit SHAs (frozen); `pre-commit autoupdate --freeze` refreshes them.
repos:
  - repo: {g[0]}
    rev: {g[1]}  # frozen: {g[2]}
    hooks:
      - id: gitleaks
  - repo: {h[0]}
    rev: {h[1]}  # frozen: {h[2]}
    hooks:
      - id: detect-private-key
      - id: check-added-large-files
        args: ["--maxkb=500"]
      - id: check-merge-conflict
      - id: check-yaml
      - id: check-toml
      - id: end-of-file-fixer
      - id: trailing-whitespace
  - repo: {r[0]}
    rev: {r[1]}  # frozen: {r[2]}
    hooks:
      - id: ruff-check
        args: [--fix]
{fmt}"""


GITLEAKS = """
# gitleaks config: default rules plus nothing extra allowed except obvious
# synthetic test fixtures. Do not add real data paths here; gitignore them.
title = "charner4 gitleaks"

[extend]
useDefault = true

[[allowlists]]
description = "Synthetic test fixtures (fake values only)"
paths = ['''(^|/)tests/fixtures/.*\\.(json|csv)$''']
regexes = ['''(?i)example\\.(com|org|net)''', '''test-[a-z-]*secret''']
"""

SECURITY = """
# Security policy

This is a private repository maintained by Charles Harner.

- Report a vulnerability privately (GitHub private advisory or directly to the owner); never in an issue.
- Secrets come only from environment variables, the server's secrets file, or GitHub Actions secrets. None are committed; gitleaks runs in pre-commit and CI over the full history.
- Personal data (tenants, players, journal, orders, receipts) never goes into git; tests use synthetic fixtures.
- See the account-wide baseline: https://github.com/charner4/.github/blob/main/docs/SECURITY-BASELINE.md
"""

LICENSE = """
Copyright (c) 2026 Charles Harner. All rights reserved.

This source code is proprietary and confidential. No permission is granted to
use, copy, modify, or distribute it, in whole or in part, without the prior
written permission of the copyright holder.
"""

EDITORCONFIG = """
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 4

[*.{yml,yaml,json,js,mjs,html,css,gs}]
indent_size = 2

[*.md]
trim_trailing_whitespace = false
"""


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("repo", type=Path)
    p.add_argument("--name", required=True)
    p.add_argument("--dotgithub-sha", required=True)
    p.add_argument("--harner-ref", default="")
    p.add_argument("--install-self", action="store_true")
    p.add_argument("--node-tests", default="")
    p.add_argument("--mypy", default="")
    p.add_argument("--no-format", action="store_true")
    p.add_argument("--release-type", default="simple")
    p.add_argument("--package-name", default="")
    p.add_argument("--version", default="0.1.0")
    p.add_argument("--public", action="store_true")
    p.add_argument("--npm", action="store_true")
    p.add_argument("--audit-reqs", default="")
    p.add_argument("--bandit-paths", default="")
    p.add_argument("--bandit-config", default="")
    a = p.parse_args()
    if len(a.dotgithub_sha) != 40:
        raise SystemExit("--dotgithub-sha must be a full 40-character commit SHA")
    root = a.repo
    wf = root / ".github" / "workflows"
    write(wf / "ci.yml", ci_yml(a))
    write(wf / "release-please.yml", release_yml(a))
    write(wf / "scorecard.yml", scorecard_yml(a))
    write(root / ".github" / "dependabot.yml", dependabot_yml(a))
    write(root / ".github" / "CODEOWNERS", "* @charner4\n")
    for rel in ("ISSUE_TEMPLATE/bug.yml", "ISSUE_TEMPLATE/feature.yml", "ISSUE_TEMPLATE/config.yml", "PULL_REQUEST_TEMPLATE.md"):
        dest = root / ".github" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DOTGITHUB / ".github" / rel, dest)
    write(root / ".pre-commit-config.yaml", precommit_yaml(a))
    write(root / ".gitleaks.toml", GITLEAKS)
    write(root / "SECURITY.md", SECURITY)
    if not a.public:
        write(root / "LICENSE", LICENSE)
    write(root / ".editorconfig", EDITORCONFIG)
    pkg: dict = {"release-type": a.release_type, "package-name": a.package_name or a.name, "changelog-path": "CHANGELOG.md"}
    if a.release_type == "python":
        pkg["extra-files"] = [{"type": "generic", "path": f"src/{a.package_name}/__init__.py"}]
    cfg = {
        "$schema": "https://raw.githubusercontent.com/googleapis/release-please/main/schemas/config.json",
        "include-component-in-tag": False,
        "bump-minor-pre-major": True,
        "packages": {".": pkg},
    }
    write(root / "release-please-config.json", json.dumps(cfg, indent=2) + "\n")
    write(root / ".release-please-manifest.json", json.dumps({".": a.version}, indent=2) + "\n")
    print(f"scaffolded {root}")


if __name__ == "__main__":
    main()
