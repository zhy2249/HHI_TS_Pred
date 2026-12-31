"""Aggregate by per-point median exactly as E8.1. Report noise without treating the windows as i.i.d. titles."""
import csv,json,random,sys,statistics as st
from pathlib import Path
def dump(path,x):
 path.parent.mkdir(exist_ok=True,parents=True)
 with path.open('w') as fp:
    w=csv.DictWriter(fp,fieldnames=list(x[0]),lineterminator='\n')
    w.writeheader();w.writerows(x)
def calc(out,data):
 rows=list(csv.DictReader((data/'time.csv').open()))
 meta=json.loads((data/'meta.json').read_text())
 keys=list(meta['programs'])
 cases=list(dict.fromkeys(x['case'] for x in rows))
 n=meta['cycles']
 assert len(rows)==len(keys)*len(cases)*n
 def tab(col):
    z={(x['case'],x['method'],int(x['cycle'])):float(x[col]) for x in rows}
    assert len(z)==len(rows)
    return {(p,k):[z[p,k,i] for i in range(n)] for p in cases for k in keys}
 v=tab('cpu_s');process=tab('process_s')
 def totals(v):return {k:sum(st.median(v[p,k]) for p in cases) for k in keys}
 def ratio(x,y):return 100*x/y
 def delta(x,y):return 100*(x/y-1)
 def medianpoint(p,k):return st.median(v[p,k])
 summary=totals(v);whole=totals(process)
 pts=[];sums=[];cycles=[]
 for p in cases:
    for k in keys:
        a=v[p,k];m=st.median(a)
        pts.append(dict(scope=meta['scope'],case=p,method=k,cycles=len(a),min_s=min(a),median_s=m,max_s=max(a),mad_s=st.median(abs(x-m) for x in a),
                   pct_current=ratio(m,medianpoint(p,'current')),pct_original_change=delta(m,medianpoint(p,'original')),
                   pct_same_current=ratio(m,medianpoint(p,'sameCurrent')),pct_same_original_change=delta(m,medianpoint(p,'sameOriginal'))))
 for i in range(n):
    c={k:sum(v[p,k][i] for p in cases) for k in keys}
    cycles.append(dict(cycle=i,**c,pct_current=ratio(c['candidate'],c['current']),pct_original_change=delta(c['candidate'],c['original'])))
 gen=random.Random(821)
 boots=[]
 for _ in range(4000):
    idx=gen.choices(range(n),k=n)
    u={k:sum(st.median(v[p,k][i] for i in idx) for p in cases) for k in ['current','candidate']}
    boots.append(ratio(u['candidate'],u['current']))
 boots.sort()
 for k in keys:
    m=summary[k]
    sums.append(dict(scope=meta['scope'],method=k,points=len(cases),rounds=n,sum_median_s=m,pct_current=ratio(m,summary['current']),
            vs_original_pct=delta(m,summary['original']),pct_same_current=ratio(m,summary['sameCurrent']),
            vs_same_original_pct=delta(m,summary['sameOriginal']),process_s=whole[k],process_pct_current=ratio(whole[k],whole['current']),
            sum_all_pct=ratio(sum(sum(v[p,k]) for p in cases),sum(sum(v[p,'current']) for p in cases))))
 for s in sums:print(s['method'],*(round(v,4) for v in list(s.values())[4:]))
 print('cycle range',min(x['pct_current'] for x in cycles),max(x['pct_current'] for x in cycles),'cycle resampling 5/95',boots[199],boots[3799])
 for z in pts:
    if z['method']=='candidate':print(z['case'],*[round(v,4) for v in list(z.values())[4:]])
 out.mkdir(exist_ok=True,parents=True)
 for name,x in [('summary',sums),('points',pts),('cycles',cycles),('time',rows)]:dump(out/(name+'.csv'),x)
 (out/'meta.json').write_text(json.dumps(dict(**meta,cycle_resampling_05=boots[199],cycle_resampling_95=boots[3799]),indent=2)+'\n')
if __name__=='__main__':calc(*map(Path,sys.argv[1:3]))
