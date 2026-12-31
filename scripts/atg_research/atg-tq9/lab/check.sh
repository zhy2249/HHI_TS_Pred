#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
lean +leanprover/lean4:v4.36.0 --version
for f in lab/*.lean; do
  lean +leanprover/lean4:v4.36.0 "$f"
done
