#!/usr/bin/env bash
# The pack's own push gate: refuses a push whose generated tables are stale or whose credits lack an allowed licence.
# Install once per clone:  ln -s ../../tools/pre-push.sh .git/hooks/pre-push   (worktrees share the clone's hooks)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
[ -f tools/build_tables.py ] || exit 0
exec python3 tools/build_tables.py --check
