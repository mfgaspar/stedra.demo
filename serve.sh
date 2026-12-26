#!/usr/bin/env bash
# Run the Stedra API for the Desktop and Web demos, from the demo's own store (home/):
#   todo-lite          the demo's real project: its runs use GitHub Copilot
#   billing-engine-v2  sample projects with work items in many statuses, made by ./setup.sh;
#   payments-api       a scripted engine plays their runs (no Copilot)
# Nothing starts on its own: every item is manual, and only a start from the app runs one.
# Local webhook-backed Jira, Azure DevOps, GitHub and Planning API samples; placeholder matrix
# counts and saved framework-generated reports from scripted sample test runs.
#   ./serve.sh               prints its available API and webhook ports
set -euo pipefail
cd "$(dirname "$0")"
source ./env.sh
if [ ! -d todo-lite ] || [ ! -d "$STEDRA_HOME/demo-repos" ]; then
  echo "The demo isn't set up: run ./setup.sh first" >&2
  exit 1
fi
checkout=""
for dir in "$STEDRA_CHECKOUT" .. ../compose.build.automate; do
  if [ -f "$dir/pyproject.toml" ] && [ -f "$DEMO_DIR/server/demo_server.py" ]; then
    checkout="$(cd "$dir" && pwd -P)"
    break
  fi
done
if [ -z "$checkout" ]; then
  echo "Can't find the Stedra checkout (pyproject.toml): put this folder next to it," >&2
  echo "or set STEDRA_CHECKOUT=/path/to/compose.build.automate" >&2
  exit 1
fi
cd "$checkout"
exec uv run python "$DEMO_DIR/server/demo_server.py" --home "$STEDRA_HOME" --real-engines --sample-data --log-level debug
