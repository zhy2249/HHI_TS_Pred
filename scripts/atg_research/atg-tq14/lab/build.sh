#!/bin/sh
set -eu
cd "$(dirname "$0")"
for f in lift four wide ring bounds;do g++ -O3 -Wall -Wextra -Werror -shared -fPIC -std=c++17 "$f.cpp" -o "$f.so";done
