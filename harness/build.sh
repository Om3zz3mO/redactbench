#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NB="${NETBIRD_DIR:-/workspaces/netbird}"
mkdir -p "$NB/proxy/redactcli" "$ROOT/bin"
# drop the "ignore" tag so Go compiles the copy
sed '/^\/\/go:build ignore$/d' "$ROOT/harness/main.go" > "$NB/proxy/redactcli/main.go"
cd "$NB"
GOTOOLCHAIN=auto go build -o "$ROOT/bin/redactcli" ./proxy/redactcli
echo "built $ROOT/bin/redactcli"
