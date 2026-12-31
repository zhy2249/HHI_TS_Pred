#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -Wall -Wextra -Werror -fPIC -shared lift15.cpp -o lift15.so
