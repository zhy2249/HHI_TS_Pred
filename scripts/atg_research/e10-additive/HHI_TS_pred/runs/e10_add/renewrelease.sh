#!/bin/bash
set -euo pipefail
python3 recover.py release
diff -qr proj/source release/source
cd release
cmake --build build/vscode-r -j9 --target EncoderApp DecoderApp > resume.log 2>&1 || { tail -10 resume.log|cut -c1-163;exit 1; }
sync -f .
date -u;ls bin/release
make -j > finish.log 2>&1 || { tail -10 finish.log|cut -c1-110;exit 1; }
sync -f .
ls bin/release;date -u
