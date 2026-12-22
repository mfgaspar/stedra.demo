#!/usr/bin/env bash
# Remove the sample repo and the demo's Stedra home (runs, worktrees, costs, work items,
# and the billing-engine-v2 / payments-api sample projects).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf todo-lite home
echo "Reset: removed todo-lite/ and the demo Stedra home/"
