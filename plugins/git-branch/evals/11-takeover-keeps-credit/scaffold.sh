#!/usr/bin/env bash
# feat/retry-cap holds one commit by another author, with a co-author, whose
# retry cap makes one try too many. The checkout is left on main.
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
mkdir -p src tests
cat >src/retry.py <<'PY'
"""Retry a call until it succeeds."""


def call(fn):
    while True:
        try:
            return fn()
        except OSError:
            continue
PY
cat >tests/test_retry.py <<'PY'
from src.retry import call


def test_returns_the_first_success() -> None:
    assert call(lambda: 1) == 1
PY
git add .gitignore src/retry.py tests/test_retry.py
git commit -q -m 'retry(feat) Retry a call until it succeeds'

git switch -q -c feat/retry-cap
cat >src/retry.py <<'PY'
"""Retry a call until it succeeds."""


def call(fn, max_attempts=3):
    attempts = 0
    while True:
        try:
            return fn()
        except OSError:
            attempts += 1
            if attempts > max_attempts:
                raise
PY
GIT_AUTHOR_NAME='Alex Rivera' GIT_AUTHOR_EMAIL=alex@example.com \
  git commit -q -am 'retry(feat) Cap the number of attempts

Co-authored-by: Sam Okafor <sam@example.com>'
git switch -q main
