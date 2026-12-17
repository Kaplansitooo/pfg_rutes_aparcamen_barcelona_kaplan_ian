#!/bin/bash
set -euo pipefail

ARREL="$HOME/Desktop/pfg/pfg_rutes_aparcamen_barcelona_kaplan_ian"
cd "$ARREL"

echo "$(date '+%Y-%m-%d %H:%M:%S') inici"
export DATABASE_URL="$(security find-generic-password -a "$(whoami)" -s pfg_database_url -w)"
source "$ARREL/.venv/bin/activate"
python data/scripts/actualitza_gasolineres.py
echo "$(date '+%Y-%m-%d %H:%M:%S') fi"