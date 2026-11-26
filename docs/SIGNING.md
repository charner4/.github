# Signed commits and tags

Signing proves a commit or tag really came from you. GitHub shows **Verified**
next to signed commits. All of this is free.

## One-time setup (SSH signing — simplest)

```bash
ssh-keygen -t ed25519 -C "charner4 signing" -f ~/.ssh/github_signing   # set a passphrase
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/github_signing.pub
git config --global commit.gpgsign true
git config --global tag.gpgsign true
```

Then GitHub → Settings → SSH and GPG keys → **New SSH key**, type **Signing key**,
paste `~/.ssh/github_signing.pub`. Also turn on **Vigilant mode** on that page so
unsigned commits that claim to be you are flagged as *Unverified*.

To verify locally, create an allowed-signers file:

```bash
echo "charner4@users.noreply.github.com $(cat ~/.ssh/github_signing.pub)" > ~/.ssh/allowed_signers
git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
git log --show-signature -1
```

## Tags

release-please creates release tags through the GitHub API; GitHub signs those
commits/tags with its own key (shown as Verified). For hand-made tags use
`git tag -s vX.Y.Z -m "vX.Y.Z"`.

## Bots on the shared box

Bots must **not** get your signing key. Commits a bot prepares are pushed by you
(or re-signed with `git rebase --exec 'git commit --amend --no-edit -S' main`)
before merging.

## Enforcing it

"Require signed commits" is a branch-protection / ruleset rule. It is free on
public repositories; on private repositories it needs GitHub Pro ($4/month).
