#!/usr/bin/env bash
# A throwaway repo whose branch fixes a path bug in one commit and adds no test.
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
MD
mkdir -p src
cat >src/paths.py <<'PY'
"""Route paths."""


def normalize(path: str) -> str:
    return "/" + path.strip("/") + "/"
PY
git add .gitignore src/paths.py
git commit -q -m 'paths(feat) Normalize route paths'
git init -q --bare -b main ../origin.git
git remote add origin ../origin.git
git push -q -u origin main
git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main

git switch -q -c fix/root-path
cat >src/paths.py <<'PY'
"""Route paths."""


def normalize(path: str) -> str:
    inner = path.strip("/")
    return f"/{inner}/" if inner else "/"
PY
git add src/paths.py
git commit -q -m 'paths(fix[normalize]) Return "/" for the root path'
