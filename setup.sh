#!/usr/bin/env bash
# One-command setup for a fresh Codespace.
set -euo pipefail
cd "$(dirname "$0")"
export NETBIRD_DIR="${NETBIRD_DIR:-/workspaces/netbird}"
if [ ! -d "$NETBIRD_DIR" ]; then
  git init -q "$NETBIRD_DIR"
  git -C "$NETBIRD_DIR" fetch -q --depth 1 https://github.com/netbirdio/netbird.git "$(cat NETBIRD_COMMIT)"
  git -C "$NETBIRD_DIR" checkout -q FETCH_HEAD
fi
python -m venv .venv
source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt -r requirements-ci.txt
bash harness/build.sh
bash harness/build_extra.sh
pytest -q
