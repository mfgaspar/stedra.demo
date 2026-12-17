# Source this in every demo terminal tab:  source ./env.sh
# Points compose at the demo's own store and puts compose on PATH.
DEMO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-${(%):-%x}}")" && pwd -P)"
export DEMO_DIR
export COMPOSE_HOME="$DEMO_DIR/home"
CHECKOUT="${COMPOSE_CHECKOUT:-$DEMO_DIR/../compose.build.automate}"
if [ -x "$CHECKOUT/.venv/bin/compose" ]; then
  # Prefer the same checkout that setup.sh and serve.sh use, not a stale global install.
  PATH="$(cd "$CHECKOUT/.venv/bin" && pwd):$PATH"
  export PATH
elif ! command -v compose >/dev/null 2>&1; then
  echo "compose not found: run uv sync in $CHECKOUT (or install compose on PATH)" >&2
  return 1
fi
echo "COMPOSE_HOME=$COMPOSE_HOME  compose=$(command -v compose)"
