"""Paired medians and cycle bootstrap. Percentages are direct ratios of sums."""
import sys,statistics as st,collections,random,json,csv,shutil
from pathlib import Path
from measure import save

def summarize(base,out):
    meta=json.loads((base/'meta.json').read_text())
    with (base/'time.csv').open() as f:
        rows=list(csv.DictReader(f))
    n=meta['cycles'];cases=list(dict.fromkeys(v['case'] for v in rows))
    keys=list(meta['hashes'])
    assert len(cases)==(8 if meta['scope'] in ('main','all32') else 4)
    data={(v['case'],v['method'],int(v['cycle'])):v for v in rows}
    assert len(data)==len(rows)==n*len(cases)*len(keys)
    assert all(v['frames']==v['md5'] for v in rows)
    for j in cases:
        for k in keys:
            assert {int(data[j,k,l]['position']) for l in range(n)}==set(range(len(keys)))
    def a(j,k,i):return float(data[j,k,i]['cpu_s'])
    def point(j,k,ix=range(n)):return st.median(a(j,k,l) for l in ix)
    def tot(k,ix=range(n)):return sum(point(j,k,ix) for j in cases)
    def ratio(x,y):return 100*x/y
    per=[];cycles=[];summary=[]
    for j in cases:
        for k in keys:
            x=point(j,k)
            v=[a(j,k,i) for i in range(n)]
            per.append(dict(case=j,method=k,cpu_s=x,min_s=min(v),max_s=max(v),mad_s=st.median(abs(z-x) for z in v),
                          pct_current=ratio(x,point(j,'Current')),pct_J1=ratio(x,point(j,'J1')),
                          pct_self_current=ratio(x,point(j,'SelfCurrent')),peak_KiB=st.median(int(data[j,k,i]['peak_KiB']) for i in range(n))))
    for i in range(n):
        t={k:sum(a(j,k,i) for j in cases) for k in keys}
        cycles.append(dict(cycle=i,**t,F2_vs_Current_pct=ratio(t['F2'],t['Current']),F2_vs_J1_pct=ratio(t['F2'],t['J1'])))
    rng=random.Random(8402)
    def boot(ix):return {k:tot(k,ix) for k in keys}
    draws=[boot(rng.choices(range(n),k=n)) for i in range(2000)]
    for k in keys:
        t=tot(k)
        intervals={}
        for anchor in ('Current','J1'):
            vals=sorted(ratio(v[k],v[anchor]) for v in draws)
            intervals.update({anchor+'_p05':vals[99],anchor+'_p95':vals[1899]})
        ext=sum(st.median(float(data[j,k,l]['external_s']) for l in range(n)) for j in cases)
        cur=sum(st.median(float(data[j,'Current',l]['external_s']) for l in range(n)) for j in cases)
        row=dict(scope=meta['scope'],method=k,cycles=n,points=len(cases),cpu_s=t,pct_current=ratio(t,tot('Current')),
            pct_J1=ratio(t,tot('J1')),pct_self_current=ratio(t,tot('SelfCurrent')),
            pct_same_mode=ratio(t,tot('OffF')) if 'OffF' in keys else '',
            external_s=ext,external_pct=ratio(ext,cur),**intervals,
            ms_above105=(t-1.05*tot('Current'))*1e3,ms_above103=(t-1.03*tot('Current'))*1e3,exe=meta['hashes'][k])
        summary.append(row)
        print(meta['scope'],k,*[round(x,5) for x in (t,row['pct_current'],row['pct_J1'],row['pct_self_current'],row['external_pct'])])
    out.mkdir(exist_ok=True,parents=True)
    for f in ('meta.json','time.csv'):
        if (base/f).resolve()!=(out/f).resolve():shutil.copy2(base/f,out/f)
    for name,z in [('points',per),('cycles',cycles),('summary',summary)]:save(out/(name+'.csv'),z)
if __name__=='__main__':
    for k in sys.argv[3:] or ['main','history','extra']:
        summarize(Path(sys.argv[1])/k,Path(sys.argv[2])/k)
