#!/usr/bin/env bash
# claude-anywhere quickstart: checks deps, starts the 24/7 claude tmux session,
# then serves the web console. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")"

SESSION="${CLAUDE_WEB_SESSION:-claude-web}"
WORKDIR="${CLAUDE_WEB_WORKDIR:-$HOME}"
CLAUDE_CMD="${CLAUDE_CMD:-claude}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8091}"

command -v tmux >/dev/null || { echo "✗ tmux not found — install it first (e.g. sudo apt install tmux)"; exit 1; }
command -v "$CLAUDE_CMD" >/dev/null || { echo "✗ '$CLAUDE_CMD' not found — install Claude Code first:"; echo "    curl -fsSL https://claude.ai/install.sh | bash"; exit 1; }
python3 -c "import fastapi, uvicorn" 2>/dev/null || python3 -m pip install -q fastapi uvicorn

if ! tmux has-session -t "$SESSION" 2>/dev/null; then
  tmux new-session -d -s "$SESSION" -c "$WORKDIR" "while true; do $CLAUDE_CMD; sleep 2; done"
  echo "✓ started tmux session '$SESSION' running Claude Code 24/7"
else
  echo "✓ tmux session '$SESSION' already running"
fi

if [ -z "${CLAUDE_WEB_TOKEN:-}" ]; then
  export CLAUDE_WEB_TOKEN="$(python3 -c 'import secrets;print(secrets.token_urlsafe(9))')"
  echo "✓ generated access token (set CLAUDE_WEB_TOKEN to pin one)"
fi

echo
echo "  ┌─────────────────────────────────────────────┐"
echo "    URL    http://$HOST:$PORT"
echo "    Token  $CLAUDE_WEB_TOKEN"
echo "  └─────────────────────────────────────────────┘"
echo
exec python3 -m uvicorn app:app --host "$HOST" --port "$PORT"
