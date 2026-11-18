#!/bin/sh
set -eu
python -m uvicorn app:app --port 18000 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true' EXIT
python ci/check.py http://127.0.0.1:18000
