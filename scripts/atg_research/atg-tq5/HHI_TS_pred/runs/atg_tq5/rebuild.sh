set -eu
python3 configure.py "$@"
for x in "$@";do
  case "$x" in
  31) (cd HHI && make -j) > update31.log 2>&1 & ;;
  21) cmake --build hhi_2_1/build --target DecoderApp EncoderApp -j2 >update21.log 2>&1 & ;;
  32) cmake --build hhi_3_2/build --target DecoderApp -j2 >update32.log 2>&1 & ;;
  esac
done
wait
grep -m3 'error:' update*.log && exit 1 || true
python3 -u stream.py "$@" > integrated.log 2>&1 || { head -5 integrated.log;tail -4 integrated.log; exit 1; }
tail -5 integrated.log
