#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for name in Register Optimal Price Structure Protocol;do lean +leanprover/lean4:v4.36.0 "$name.lean";done
