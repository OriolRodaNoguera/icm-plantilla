#!/usr/bin/env bash
# Tests deterministas de los scripts compartidos del espacio (_shared/scripts/).
# Sin modelos, sin red, sin coste. Correr antes de cada commit que toque un script de aquí o la guía.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
PY="$ROOT/.venv/bin/python3"
[ -x "$PY" ] || PY=python3
cd "$ROOT"
"$PY" -m unittest discover -s _shared/scripts/tests -v
