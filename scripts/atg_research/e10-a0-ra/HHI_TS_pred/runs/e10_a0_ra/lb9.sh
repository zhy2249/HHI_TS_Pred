#!/bin/bash
set -eu
for v in "$@";do
  bash test.sh "$v" small
done
