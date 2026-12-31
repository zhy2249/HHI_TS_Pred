#!/bin/sh
set -eu
cd "$(dirname "$0")"
sh build.sh
g++ -std=c++17 -Wall -Wextra -Werror -fPIC -O3 -shared bridge.cpp -o bridge.so
g++ -std=c++17 -O3 -fPIC -Wall -Wextra -Werror -shared partition.cpp -o alltables.so
g++ -std=c++17 -O3 -fPIC -Wall -Wextra -Werror -shared repair.cpp -o light.so
g++ -std=c++17 -O3 -fPIC -Wall -Wextra -Werror -shared dynamic.cpp -o history9.so
