#!/usr/bin/env bash
# Act 0: create the sample repo todo-lite with nothing but its brief, ready for compose, and
# the billing-engine-v2 and payments-api sample projects that ./serve.sh shows next to it.
# The sample projects get their work items by running them once here, with a scripted engine
# (no Copilot, about 40 seconds); nothing is left running. Running setup again makes the
# sample projects again and keeps todo-lite.
set -euo pipefail
cd "$(dirname "$0")"
source ./env.sh
if [ ! -f "$DEMO_DIR/config.yml" ]; then
  echo "Missing demo config: $DEMO_DIR/config.yml" >&2
  exit 1
fi
mkdir -p "$COMPOSE_HOME"
cp "$DEMO_DIR/config.yml" "$COMPOSE_HOME/config.yml"
echo "model: $(sed -n 's/^ *model: *//p' "$COMPOSE_HOME/config.yml")"

# create_repo NAME BRIEF
create_repo() {
  local name="$1" brief="$2"
  if [ -e "$DEMO_DIR/$name" ]; then
    echo "$name/ already exists: kept (run ./reset.sh to start over)"
    return
  fi
  mkdir -p "$DEMO_DIR/$name/docs"
  cp "$DEMO_DIR/$brief" "$DEMO_DIR/$name/brief.md"
  cp -r "$DEMO_DIR/brand" "$DEMO_DIR/$name/brand"

  (
    cd "$DEMO_DIR/$name"
    git init -q -b main
    compose init --engine copilot >/dev/null
    git add .
    git commit -qm "Brief and compose"
  )
  echo "Ready: $DEMO_DIR/$name"
}

new_todo_lite=false
if [ ! -e "$DEMO_DIR/todo-lite" ]; then
  new_todo_lite=true
fi
create_repo todo-lite brief.md

# Register it with the demo's compose store (the API serves registered repos).
for name in todo-lite; do
  if ! compose repo list 2>/dev/null | grep -q "$name"; then
    compose repo add "$DEMO_DIR/$name" --name "$name" >/dev/null
  fi
done

# The sample projects: the Compose checkout's demo server makes them in home/ with its scripted
# engine (no coding agent, no desktop notifications), then exits.
checkout=""
for dir in ${COMPOSE_CHECKOUT:+"$COMPOSE_CHECKOUT"} .. ../compose.build.automate; do
  if [ -f "$dir/pyproject.toml" ] && [ -f "$DEMO_DIR/server/demo_server.py" ]; then
    checkout="$(cd "$dir" && pwd -P)"
    break
  fi
done
if [ -z "$checkout" ]; then
  echo "Skipped the sample projects: can't find the Compose checkout (pyproject.toml)." >&2
  echo "Put this folder next to it, or set COMPOSE_CHECKOUT, and run ./setup.sh again." >&2
else
  echo "Making the billing-engine-v2 and payments-api sample projects (about 40 seconds)..."
  (cd "$checkout" && COMPOSE_NOTIFY=0 uv run python "$DEMO_DIR/server/demo_server.py" --home "$COMPOSE_HOME" --seed-only \
    --real-engines --sample-data) | sed -n '/^Seeded/,/dashboard/p'
fi

echo
if [ "$new_todo_lite" = true ]; then
  echo "Todo Lite is at its brief-only starting point; Fidelity Consolidation has not run (expected)."
  echo "Start it when ready with: cd todo-lite && compose consolidation docs/"
else
  (cd todo-lite && compose consolidation status)
fi
echo
echo "Next, in each terminal tab:  source ./env.sh && cd todo-lite"
echo "./serve.sh serves todo-lite and the two sample projects to the Desktop and Web apps."
