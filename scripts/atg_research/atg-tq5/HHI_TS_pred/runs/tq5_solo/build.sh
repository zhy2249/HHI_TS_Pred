set -eu
python3 independent.py
build_tq5_solo() {
  cmake -S "F$1" -B "F$1/build" -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF > "build$1.log" 2>&1
  cmake --build "F$1/build" --target DecoderApp EncoderApp -j4 >>"build$1.log" 2>&1
}
build_tq5_solo 3 &
first=$!
build_tq5_solo 5 &
second=$!
wait "$first" && wait "$second"
