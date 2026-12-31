"""Paired timing of the same original streams using two traversals. Lower is faster."""
import os,sys,json,statistics,re
from pathlib import Path
from validate import decode,models
from ledger import dump
root,out=map(Path,sys.argv[1:3])
where=root/'paired';where.mkdir(exist_ok=True)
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
            for method in (['release/bin','fast'] if (i+j+k)%2==0 else ['fast','release/bin']):
                which='packed' if method!='fast' else method
                log=where/(name+f'-{i}-{m}-{which}.log')
                md5=decode(root/method/'DecoderApp',path,m,len(ref),log)
                assert ref==md5
                s=log.read_text()
                sec=float(re.search(r'Total Time:\s+([0-9.]+) sec',s)[1])
                peak=int(re.search(r'VmHWM=\s+([0-9]+) KB',s)[1])
                data.append(dict(case=name,repeat=i,order=k,mode=m,impl=which,decoder_seconds=sec,VmHWM_KiB=peak))
    print('verified pair cycle',i,flush=True)
dump(out/'paired_times.csv',data)
summary=[]
for which in ['packed','fast']:
    sub=[]
    for name in cases:
        a=[statistics.median(z['decoder_seconds'] for z in data if z['case']==name and z['mode']==m and z['impl']==which) for m in range(5)]
        sub.append(dict(impl=which,case=name,**dict(zip(models,a))))
    summary+=sub
    for m in models:
        total=sum(z[m] for z in sub)
        print(which,m,total,100*(total/sum(z['current'] for z in sub)-1),100*(total/sum(z['e41'] for z in sub)-1),flush=True)
dump(out/'paired_medians.csv',summary)
