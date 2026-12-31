"""Paired decoder CPU times from raw records, one median per stream and per decoder."""
from pathlib import Path
import csv,json,itertools,sys,random,statistics as st,shutil
from time85 import save
def summarize(src,dest):
    meta=json.loads((src/'meta.json').read_text())
    with (src/'time.csv').open()as fp:raw=list(csv.DictReader(fp))
    n=meta['cycles'];keys=list(meta['hashes']);scope=meta['scope']
    points=list(dict.fromkeys(v['case'] for v in raw))
    assert len(points)==dict(main=8,history=8,hold=8,pilot=4,complex=2)[scope]
    rows={(z['case'],z['method'],int(z['cycle'])):z for z in raw}
    assert len(raw)==len(rows)==len(keys)*n*len(points)
    assert all(int(v['md5'])==int(v['frames']) and float(v['cpu_s'])>0 for v in raw)
    for case in points:
        for m in keys:
            assert {int(rows[case,m,i]['position']) for i in range(n)}.issubset(set(range(len(keys))))
            if n==len(keys):
                assert {int(rows[case,m,i]['position'])for i in range(n)}==set(range(len(keys)))
    for c,i in itertools.product(points,range(n)):
        assert len(set(int(rows[c,m,i]['position']) for m in keys))==len(keys)
    def sec(c,m,i,col='cpu_s'):return float(rows[c,m,i][col])
    def median(c,m,indices=range(n),col='cpu_s'):
        return st.median(sec(c,m,i,col)for i in indices)
    def total(m,pts=points,indices=range(n),col='cpu_s'):
        return sum(median(c,m,indices,col) for c in pts)
    rng=random.Random(8501)
    samples=[]
    for _ in range(2000):
        ix=rng.choices(range(n),k=n)
        samples.append({k:total(k,indices=ix)for k in keys})
    def rates(k,d):
        return {f'pct_{a}':100*d[k]/d[a]for a in ('Current','F2','SelfCurrent','J1','E8.2','E85-B')if a in keys}
    clock=[];per=[];means=[];breakdown=[]
    for i in range(n):
        s={k:sum(sec(c,k,i) for c in points)for k in keys}
        for k in keys:clock.append(dict(cycle=i,method=k,cpu_s=s[k],**rates(k,s)))
    for c in points:
        s={k:median(c,k)for k in keys}
        for k in keys:
            v=[sec(c,k,i)for i in range(n)]
            per.append(dict(scope=scope,case=c,title=c.split('_')[1],qp=int(c.split('_q')[-1]),method=k,median_s=s[k],
                       min_s=min(v),max_s=max(v),mad_s=st.median(abs(y-s[k]) for y in v),peak_KiB=median(c,k,col='peak_KiB'),
                       **rates(k,s)))
    for sel in ('title','qp'):
        for label in sorted({x[sel] for x in per}):
            pts=list(dict.fromkeys(v['case']for v in per if v[sel]==label))
            denom={k:total(k,pts)for k in keys}
            for k in keys:
                breakdown.append(dict(scope=scope,category=sel,label=label,n=len(pts),method=k,seconds=denom[k],**rates(k,denom)))
    s={k:total(k)for k in keys}
    for k in keys:
        bound={}
        for a in ['Current','F2']:
            ratios=sorted(100*by[k]/by[a] for by in samples)
            bound[a+'_p05']=ratios[99];bound[a+'_p95']=ratios[1899]
        secs=total(k,col='external_s')
        pts=[v for v in per if v['method']==k]
        means.append(dict(scope=scope,method=k,points=len(pts),cycles=n,cpu_s=s[k],**rates(k,s),external_s=secs,
             external_pct=100*secs/total('Current',col='external_s'),**bound,peak_point_pct=max(float(z['pct_Current'])for z in pts),
             peak_median_KiB=max(z['peak_KiB'] for z in pts),within105=sum(z['pct_Current']<=105 for z in pts),sha256=meta['hashes'][k]))
    dest.mkdir(exist_ok=True,parents=True)
    if src.resolve()!=dest.resolve():
        for name in ('meta.json','time.csv'):shutil.copyfile(src/name,dest/name)
    for name,data in [('cycles',clock),('points',per),('summary',means),('groups',breakdown)]:save(dest/(name+'.csv'),data)
    for item in means:
        print(scope,item['method'],*(round(item[k],5)for k in ('cpu_s','pct_Current','pct_F2','peak_point_pct')))
    return means
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    summarize(*map(Path,sys.argv[1:3]))
