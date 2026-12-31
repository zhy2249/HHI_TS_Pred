#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -Wall -Wextra -Werror -fno-fast-math -ffp-contract=off -fPIC -shared carry.cpp cert.cpp -o angles.so
