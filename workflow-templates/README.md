# Caller templates

`scripts/scaffold.py` writes these into a repository (ci.yml, release-please.yml,
scorecard.yml, dependabot.yml, pre-commit, gitleaks config, SECURITY.md, LICENSE,
CODEOWNERS, issue/PR templates). It refuses anything but a full 40-character SHA
for the reusable-workflow ref.

    python scripts/scaffold.py ../my-repo --name my-repo --dotgithub-sha <sha> \
        --harner-ref v0.1.0 --release-type python --package-name mypkg
