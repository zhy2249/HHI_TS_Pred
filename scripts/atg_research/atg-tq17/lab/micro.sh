#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared micro.cpp -o count.so
python3 micro.py
