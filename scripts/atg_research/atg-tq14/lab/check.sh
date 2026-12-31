#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for k in Exit Moves Proof Readout Shell Solver;do lean +leanprover/lean4:v4.36.0 "$k.lean";done
