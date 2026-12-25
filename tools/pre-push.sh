#!/usr/bin/env bash
# The pack's own push gate: refuses a push whose generated tables are stale or whose credits lack an allowed licence.
# Install once per clone: install -m 755 tools/pre-push.sh "$(git rev-parse --git-common-dir)/hooks/pre-push"   (worktrees share the hooks)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
[ -f tools/build_tables.py ] || exit 0
exec python3 tools/build_tables.py --check
