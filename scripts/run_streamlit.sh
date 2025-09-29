#!/usr/bin/env bash
set -euo pipefail

# Activate env if present
if [ -f .venv/bin/activate ]; then
  source .venv/bin/activate
fi

# Make the repo root importable (so `ipp_agent` resolves)
export PYTHONPATH="$(pwd):${PYTHONPATH:-}"

exec streamlit run app/streamlit_app.py