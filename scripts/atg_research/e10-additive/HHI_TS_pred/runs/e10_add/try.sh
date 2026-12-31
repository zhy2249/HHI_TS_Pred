#!/bin/bash
set -euo pipefail
root=$1
name=$2
slug=$3
shift 3
python3 lab/direct_model.py "$root" "$name" "$@"
mkdir -p trial/"$slug"
cp proj/source/Lib/CommonLib/Contexts.cpp trial/"$slug"/trial.cpp
ln -sfn "../../$root/streams/$name" trial/"$slug"/streams
python3 lab/link.py trial/"$slug"/trial.cpp trial/"$slug"/DecoderApp > trial/"$slug"/link.log 2>&1 || { head -6 trial/"$slug"/link.log|cut -c1-172;exit 1; }
