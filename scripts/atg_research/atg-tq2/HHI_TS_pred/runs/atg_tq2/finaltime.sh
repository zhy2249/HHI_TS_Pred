set -eu
while [ ! -s restore/HHI/bin/release/EncoderApp ] || [ ! -s restore/HHI/bin/release/DecoderAnalyserApp ] || [ ! -e directH/lowdelay_FourPeople_s512_f3_q37/receipt.json ] || [ ! -e directH/lowdelay_RaceHorsesC_s224_f3_q37/receipt.json ]; do sleep 3; done
sleep 5
python3 cpu_pack.py Pack original OFF H8 > cpuPack.log 2>&1
python3 -c "from reportdata import timing;timing('cpuPack.csv','statsPack')"
