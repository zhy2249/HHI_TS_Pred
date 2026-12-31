set -eu
python3 gen.py 10 20
build_sir_individual(){
 cmake -S "$1" -B "$1/build" -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF >"build$2.log" 2>&1
 cmake --build "$1/build" --target DecoderApp EncoderApp -j4 >>"build$2.log" 2>&1
}
build_sir_individual HHI 1 &
first=$!
build_sir_individual S2G0 2 &
second=$!
wait "$first" && wait "$second"
