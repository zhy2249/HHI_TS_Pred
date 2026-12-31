#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean +leanprover/lean4:v4.36.0 --version
for f in Receipt Pool Slack Channel Design Frontier;do lean +leanprover/lean4:v4.36.0 "$f.lean";done
