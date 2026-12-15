#!/usr/bin/env bash
# Lay the production repository's public research inputs (data/ and research/) over this workspace, read-only.
# Files tracked here always win (no overwrite). Nothing laid over is committed (.gitignore). The production commit
# used is recorded in .production-commit so a cycle can cite exactly which inputs it read.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
src=$(mktemp -d)
trap 'rm -rf "$src"' EXIT
git clone --quiet --depth 1 --filter=blob:none --sparse https://github.com/landrumc16/College-Football-Analytics "$src"
git -C "$src" sparse-checkout set data research
git -C "$src" archive HEAD data research | tar -x --skip-old-files
git -C "$src" rev-parse HEAD > .production-commit
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "overlay changed a tracked file; stopping" >&2; git status --short --untracked-files=no >&2; exit 1
fi
echo "production inputs at $(cat .production-commit)"
