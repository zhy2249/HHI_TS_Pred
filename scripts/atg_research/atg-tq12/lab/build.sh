#!/bin/sh
set -eu
cd "$(dirname "$0")"
for name in solver frontier;do g++ -Wall -Wextra -Werror -O3 -fPIC -shared -std=c++17 "$name.cpp" -o "$name.so"; done
