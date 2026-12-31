#!/bin/sh
set -eu
cd "$(dirname "$0")"
for t in map lift; do g++ -std=c++17 -Wall -Wextra -Werror -O3 -fPIC -shared "$t.cpp" -o "$t.so";done
g++ -std=c++17 -Wall -Wextra -Werror -O3 -fPIC -shared grade.cpp -o price13.so
