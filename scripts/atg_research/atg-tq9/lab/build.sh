#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -fPIC -shared -Wall -Wextra -Werror -fno-fast-math -ffp-contract=off line.cpp free.cpp -o line.so
