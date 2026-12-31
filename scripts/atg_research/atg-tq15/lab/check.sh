#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for k in Price Centers Orbit Rectangle Bound Envelope;do lean +leanprover/lean4:v4.36.0 "$k.lean";done
