#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for k in State Operator Paths Scarcity Dictionary Audit;do lean +leanprover/lean4:v4.36.0 "$k.lean";done
