#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -Wall -Wextra -Werror -fPIC -O3 -shared loss.cpp -o loss.so
