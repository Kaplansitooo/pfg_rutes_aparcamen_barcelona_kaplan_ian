#!/bin/bash
set -euo pipefail

cd "$HOME/voram-diari"
echo "$(date '+%Y-%m-%d %H:%M:%S') inici"

for intent in {1..10}; do
  curl -s --head --max-time 10 https://energia.serviciosmin.gob.es > /dev/null && break
  sleep 30
done

DATABASE_URL="$(security find-generic-password -a "$(whoami)" -s pfg_database_url -w)"
export DATABASE_URL

.venv/bin/python actualitza_gasolineres.py
echo "$(date '+%Y-%m-%d %H:%M:%S') fi"