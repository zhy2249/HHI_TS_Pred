set -e
python3 native.py >native.log 2>&1 || (head -25 native.log;exit 1)
TQ_TRACE=1 ./TQ2Read -b int/lowdelay_RaceHorsesC_s224_f3_q22/127/stream.bin > demo.log 2>&1 || (tail -10 demo.log; exit 1)
tail -10 demo.log
