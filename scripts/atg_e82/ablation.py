"""Publish the complete screening record. Never pool different cohorts."""
from pathlib import Path
import csv,json,statistics as st,collections,sys,shutil
from stats import dump
r,out=map(Path,sys.argv[1:3])
spec=['pre','first','second','third','fourth','fifth','layout','lt','common']
summary=[];timings=[]
for key in spec:
    sub=r/key
    meta=json.loads((sub/'meta.json').read_text())
    rows=list(csv.DictReader((sub/'time.csv').open()))
    cases=list(dict.fromkeys(z['case'] for z in rows))
    methods=list(dict.fromkeys(z['method'] for z in rows))
    times={}
    n=meta.get('rounds',meta.get('cycles'))
    for m in methods:
        val=0
        for k in cases:
            q=[float(x['cpu_s']) for x in rows if x['method']==m and x['case']==k]
            assert len(q)==n
            val+=st.median(q)
        times[m]=val
    for m,x in times.items():
        summary.append(dict(stage=key,points=len(cases),cycles=n,method=m,cpu_s=round(x,6),pct=100*x/times['current'],
                            sha256=meta['programs'][m][2] if 'programs'in meta else meta['apps'][m][1]))
    for z in rows:
        timings.append(dict(stage=key,case=z['case'],cycle=z.get('cycle',z.get('round')),position=z.get('position',z.get('pos')),method=z['method'],cpu_s=z['cpu_s']))
dump(out/'ablation.csv',summary);dump(out/'screen_times.csv',timings)
hot=[]
for f in ('current','e81'):
    original=list(csv.DictReader((r/'pc'/(f+'.csv')).open()))
    n=sum(int(v['n']) for v in original)
    for v in original:
        name=v['symbol']
        if any(k in name for k in ('AtgPath::','dataBaseGen','decodeBin(','residual_coding_subblock(')) or name=='outside':
            hot.append(dict(mode=f,total=n,**v))
dump(out/'profile.csv',hot)
for k in ['pre','first','second','third','fourth','fifth','layout','lt','common']:
    print(k,[(v['method'],round(v['pct'],2)) for v in summary if v['stage']==k])

