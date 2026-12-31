"""Simultaneously start one three-frame point on six separate physical cores, one process per mode."""
import csv,time,os,sys,json,subprocess
from pathlib import Path
from time85 import clean,save,sha
from remux import count
from ledger import summary
from audit85 import names
stage,pair,streams,dest,cores=Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),list(map(int,sys.argv[5].split(',')))
assert len(cores)==len(set(cores))==6
case='lowdelay_RaceHorsesC_s224_f3_q37'
smt=[Path(f'/sys/devices/system/cpu/cpu{i}/topology/thread_siblings_list').read_text().strip() for i in cores]
assert len(set(smt))==6
tasks=[]
stamp=sha(pair/'EncoderApp')
for m,c in zip(names,cores):
    d=stage/case/f'v{m}'
    if (d/'run.json').is_file():continue
    assert not d.exists(),str(d)
    cmd=['taskset','-c',str(c),sys.executable,str(Path(__file__).with_name('point85.py')),str(stage),str(pair),'CP1',
         str(Path(__file__).with_name('encode-case.txt')),'1',str(m)]
    tasks.append(subprocess.Popen(cmd,env=clean()))
if tasks:assert all(p.wait()==0 for p in tasks)
q=[]
for m,c in zip(names,cores):
    d=stage/case/f'v{m}';v=json.loads((d/'run.json').read_text())
    assert v['job']['encoder']==stamp and v['job']['mode']==m
    b=(d/'stream.bin').read_bytes()
    assert b==(streams/case/f'v{m}.bin').read_bytes()
    assert sha(d/'verify.yuv')==sha(d/'rec.yuv')==v['rec']
    poc,quality,t=summary(d/'encode.log',3,b,30)
    q.append(dict(case=case,mode=m,method=names[m],core=c,user_s=t,elapsed_s=v['wall'],bits=count(b),
                       encoder=stamp,stream=v['stream'],reconstruction=v['rec']))
assert len({v['reconstruction']for v in q})==1
for v in q:v['pct_current']=100*v['user_s']/q[0]['user_s']
save(dest/'encoding_time.csv',q)
print(time.asctime(),'verified',len(q))
