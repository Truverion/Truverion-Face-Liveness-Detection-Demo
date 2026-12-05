#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export LD_LIBRARY_PATH="/usr/lib/openvino${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
PYTHON=python3
if [[ -x .venv/bin/python ]]; then
  PYTHON=.venv/bin/python
fi
case "${1:-}" in
  -s|--streamlit) exec "$PYTHON" -m streamlit run streamlit/app.py --server.headless true --server.address 0.0.0.0 --server.port "${STREAMLIT_PORT:-8501}" --client.toolbarMode minimal ;;
  -f|--fastapi) exec "$PYTHON" -m uvicorn fastapi_app:app --app-dir fastapi --host "${HOST:-0.0.0.0}" --port "${PORT:-8000}" ;;
  -h|--help|"") echo "Usage: ./run_all.sh -s (Streamlit) | -f (FastAPI)" ;;
  *) echo "Invalid option: $1" >&2; exit 2 ;;
esac
