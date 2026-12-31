#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for t in Carry Quotient Synthesis Geometry Certificate;do lean +leanprover/lean4:v4.36.0 "$t.lean";done
