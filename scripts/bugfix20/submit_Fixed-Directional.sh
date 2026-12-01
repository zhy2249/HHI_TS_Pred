#!/bin/sh
set -eu
[ "$#" -eq 0 ] || { echo "This script takes no arguments." >&2; exit 2; }
exec python3 "$(dirname "$0")/submit.py" submit_Fixed-Directional
