#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
source .sandbox/venv/bin/activate
export UV_CACHE_DIR=$PWD/.sandbox/cache
trap './sandbox.sh stop' EXIT
for phase in "${@:-install}"; do
 if [ "$phase" = removed ]; then
   cp demo/removed.py .sandbox/school/app.py
   uv pip uninstall dash-plandalf
 else
   cp -R demo/. .sandbox/school/
   uv pip install --reinstall-package dash-plandalf dist/*.whl
 fi
 ./sandbox.sh start
 python tests/http_check.py "$phase"
 ./sandbox.sh stop
done
