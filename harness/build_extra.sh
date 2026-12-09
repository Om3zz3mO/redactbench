#!/usr/bin/env bash
# Builds bin/redactcli_extra: NetBird's redactor plus the Go rules in gorules/.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NB="${NETBIRD_DIR:-/workspaces/netbird}"
PKG="$NB/proxy/internal/middleware/builtin/llm_guardrail"
mkdir -p "$NB/proxy/redactcli_extra" "$ROOT/bin"
cp "$ROOT/gorules/extra.go" "$PKG/redactbench_extra.go"
cp "$ROOT/gorules/extra_test.go" "$PKG/redactbench_extra_test.go"
sed '/^\/\/go:build ignore$/d' "$ROOT/harness/extra_main.go" > "$NB/proxy/redactcli_extra/main.go"
cd "$NB"
GOTOOLCHAIN=auto go build -o "$ROOT/bin/redactcli_extra" ./proxy/redactcli_extra
echo "built $ROOT/bin/redactcli_extra"
