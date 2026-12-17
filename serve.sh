#!/usr/bin/env bash
# Run the Compose API for the Desktop and Web demos, from the demo's own store (home/):
#   todo-lite          the demo's real project: its runs use GitHub Copilot
#   billing-engine-v2  sample projects with work items in many statuses, made by ./setup.sh;
#   payments-api       a scripted engine plays their runs (no Copilot)
# Nothing starts on its own: every item is manual, and only a start from the app runs one.
# Sample data is on: sample Jira / Azure DevOps / GitHub backlogs and a placeholder test matrix.
#   ./serve.sh               prints its available API and webhook ports
set -euo pipefail
cd "$(dirname "$0")"
source ./env.sh
if [ ! -d todo-lite ] || [ ! -d "$COMPOSE_HOME/demo-repos" ]; then
  echo "The demo isn't set up: run ./setup.sh first" >&2
  exit 1
fi
checkout=""
for dir in ${COMPOSE_CHECKOUT:+"$COMPOSE_CHECKOUT"} .. ../compose.build.automate; do
  if [ -f "$dir/pyproject.toml" ] && [ -f "$DEMO_DIR/server/demo_server.py" ]; then
    checkout="$(cd "$dir" && pwd -P)"
    break
  fi
done
if [ -z "$checkout" ]; then
  echo "Can't find the Compose checkout (pyproject.toml): put this folder next to it," >&2
  echo "or set COMPOSE_CHECKOUT=/path/to/compose.build.automate" >&2
  exit 1
fi
cd "$checkout"
exec uv run python "$DEMO_DIR/server/demo_server.py" --home "$COMPOSE_HOME" --real-engines --sample-data --log-level debug
