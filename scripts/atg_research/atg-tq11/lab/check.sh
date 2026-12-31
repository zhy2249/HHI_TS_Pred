#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for t in Support Frontier Counting Mass Law;do lean +leanprover/lean4:v4.36.0 "$t.lean";done
