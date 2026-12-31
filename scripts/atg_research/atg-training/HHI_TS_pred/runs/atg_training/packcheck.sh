set -eu
python3 dist.py
cd clean/HHI
make -j >../../clean.log 2>&1
test -x bin/release/CabacModelTraining && test -x bin/release/CabacTraining && test ! -e bin/release/CabacModelCollect
ls -lh bin/release
cmake --build build/vscode-r --target CabacModelCollect -j4 > ../../collector-clean.log 2>&1
tail -2 ../../collector-clean.log
