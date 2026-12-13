#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
rev="$(tr -d '\r\n' < engine.lock)"
[[ "$rev" =~ ^[0-9a-f]{40}$ ]]
if [[ -e engine ]]; then
  echo 'engine already exists; move it away before preparing a clean build' >&2
  exit 1
fi
git lfs version
GIT_LFS_SKIP_SMUDGE=1 git clone --no-checkout --filter=blob:none https://github.com/avavo/WinXclipse.git engine
GIT_LFS_SKIP_SMUDGE=1 git -C engine checkout --detach "$rev"
mkdir -p "$root/.wined-lfs"
git -C engine config lfs.storage "$root/.wined-lfs"
git -C engine lfs pull
git -C engine submodule update --init --recursive
python3 scripts/apply-overlay.py engine
