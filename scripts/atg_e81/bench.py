"""Counterbalanced short-window decoder timing. No YUV writes. All hashes verified each run."""
import os,sys,json,statistics,re,random
from pathlib import Path
from validate import decode,models
from streams import sha
from ledger import dump
root,out,exe=Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])
where=root/'timing';where.mkdir(exist_ok=True)
cases=[s.split()[1] for s in (root/'main.txt').read_text().splitlines()]
order=[0,3,1,4,2]
data=[]
for i in range(5):
    for j,name in enumerate(cases if i%2==0 else cases[::-1]):
        folder=root/'data'/name
        ref=json.loads((folder/'ready.json').read_text())['md5']
        for k in range(5):
            m=order[(j+i+k)%5]
            path=folder/'input.bin' if m==0 else root/'mix-main'/name/'trial.bin' if m==4 else root/'main'/name/models[m]/'trial.bin'
            log=where/(name+f'-{i}-{m}.log')
            md5=decode(exe,path,m,len(ref),log)
            assert ref==md5
            s=log.read_text()
            value=float(re.search(r'Total Time:\s+([0-9.]+) sec',s)[1])
            peak=int(re.search(r'VmHWM=\s+([0-9]+) KB',s)[1])
            data.append(dict(case=name,repeat=i,order=k,mode=m,decoder_seconds=value,VmHWM_KiB=peak))
    print('verified cycle',i,flush=True)
dump(out/'decode_times.csv',data)
summary=[]
for name in cases:
    a=[statistics.median(z['decoder_seconds'] for z in data if z['case']==name and z['mode']==m) for m in range(5)]
    summary.append(dict(case=name,**dict(zip(models,a))))
dump(out/'decode_medians.csv',summary)
for m in models:
    total=sum(z[m] for z in summary)
    print(m,total,100*(total/sum(z['current'] for z in summary)-1),100*(total/sum(z['e41'] for z in summary)-1),flush=True)
