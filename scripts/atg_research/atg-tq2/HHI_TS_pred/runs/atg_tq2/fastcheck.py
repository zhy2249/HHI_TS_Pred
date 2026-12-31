from cpu import clock
from common import *
for k in ('lowdelay_RaceHorsesC_s160_f3_q22','lowdelay_FourPeople_s448_f3_q37'):
    for m in ('H8','G4','joint-fast','OFF-fast'):
        row=clock(k,m,3);print(row['case'],row['method'],row['cpu'],flush=True)
