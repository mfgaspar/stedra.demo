# Source this in every demo terminal tab:  source ./env.sh
# Points Stedra at the demo's own store and puts sted on PATH.
DEMO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-${(%):-%x}}")" && pwd -P)"
export DEMO_DIR
export STEDRA_HOME="${STEDRA_HOME:-$DEMO_DIR/home}"
export STEDRA_CHECKOUT="${STEDRA_CHECKOUT:-$DEMO_DIR/../compose.build.automate}"
if [ -f "$STEDRA_HOME/compose.db" ]; then
  echo "Found legacy demo database: $STEDRA_HOME/compose.db" >&2
  echo "Back up anything you need, then run ./reset.sh and ./setup.sh; no files were changed." >&2
  return 1
fi
if [ -x "$STEDRA_CHECKOUT/.venv/bin/sted" ]; then
  # Prefer the same checkout that setup.sh and serve.sh use, not a stale global install.
  PATH="$(cd "$STEDRA_CHECKOUT/.venv/bin" && pwd):$PATH"
  export PATH
elif ! command -v sted >/dev/null 2>&1; then
  echo "sted not found: run uv sync in $STEDRA_CHECKOUT (or install Stedra on PATH)" >&2
  return 1
fi
echo "STEDRA_HOME=$STEDRA_HOME  sted=$(command -v sted)"
