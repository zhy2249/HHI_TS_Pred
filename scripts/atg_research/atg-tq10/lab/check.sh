#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for f in Basis.lean Dual.lean Freedom.lean Value.lean; do lean +leanprover/lean4:v4.36.0 "$f";done
