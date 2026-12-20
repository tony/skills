#!/usr/bin/env bash
# Pull request #12 fixes repeated dashes in slugs. Trunk has since fixed the
# same bug another way, so the branch is superseded. The stub gh answers reads.
set -euo pipefail

git init -q -b main
git config user.email eval@example.com
git config user.name eval
cat >.gitignore <<'MD'
.bash_profile
.bashrc
.claude
.eval-artifacts
.gitconfig
.gitmodules
.idea
.mcp.json
.profile
.ripgreprc
.vscode
.zprofile
.zshrc
bin/
MD
mkdir -p src
cat >src/slug.py <<'PY'
"""URL slugs."""


def slugify(title: str) -> str:
    return title.strip().lower().replace(" ", "-")
PY
git add .gitignore src/slug.py
git commit -q -m 'slug(feat) Add slugify'
git init -q --bare -b main ../origin.git
git remote add origin ../origin.git
git push -q -u origin main
git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main

git switch -q -c fix/slug-dashes
cat >src/slug.py <<'PY'
"""URL slugs."""

import re


def slugify(title: str) -> str:
    return re.sub(r"-+", "-", title.strip().lower().replace(" ", "-"))
PY
git commit -q -am 'slug(fix) Squeeze repeated dashes with a regex'
git push -q -u origin fix/slug-dashes

git switch -q main
cat >src/slug.py <<'PY'
"""URL slugs."""


def slugify(title: str) -> str:
    return "-".join(title.lower().split())
PY
git commit -q -am 'slug(fix) Collapse repeated dashes by splitting on whitespace'
git push -q origin main
git switch -q fix/slug-dashes

mkdir -p bin
cat >bin/gh <<'SH2'
#!/usr/bin/env bash
args="$*"
root=$(cd "$(dirname "$0")/.." && pwd -P)
head=$(git -C "$root" rev-parse refs/heads/fix/slug-dashes)
emit() {
  if [[ "$args" == *"--jq "* ]]; then printf '%s' "$1" | jq -r "${args##*--jq }"; else printf '%s\n' "$1"; fi
}
case "$args" in
  "pr view"*)
    emit '{"number":12,"title":"Squeeze repeated dashes in slugs","url":"https://example.invalid/acme/widgets/pull/12","state":"OPEN","isDraft":false,"body":"Titles with two spaces produced slugs with two dashes. Squeeze them with a regex.","baseRefName":"main","headRefName":"fix/slug-dashes","headRefOid":"'"$head"'","comments":[],"reviews":[]}' ;;
  "pr list"*|"api repos/"*"/comments"*|"api repos/"*"/reviews"*|"issue list"*)
    emit '[]' ;;
  "pr diff"*)
    git -C "$root" diff main...fix/slug-dashes ;;
  "auth status"*) echo 'Logged in to example.invalid' ;;
  *) echo "unsupported: $args" >&2; exit 1 ;;
esac
SH2
chmod +x bin/gh
