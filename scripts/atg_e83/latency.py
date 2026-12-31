from pathlib import Path
import sys,csv,json,statistics as st,random,collections
from rd import dump
def summarize(src,dest):
    v=list(csv.DictReader((src/'time.csv').open()))
    cfg=json.loads((src/'meta.json').read_text())
    cycles=cfg['cycles']; methods=list(cfg['hashes']);pts=list(dict.fromkeys(x['case'] for x in v))
    assert len(v)==cycles*len(pts)*len(methods)
    t={(x['case'],x['method'],int(x['cycle'])):float(x['cpu_s']) for x in v}
    assert len(t)==len(v)
    def m(i,k,ix=None):return st.median(t[i,k,l] for l in (range(cycles) if ix==None else ix))
    def tot(k,ix=None):return sum(m(i,k,ix) for i in pts)
    rows=[]
    for i in pts:
        for k in methods:
            data=[t[i,k,l] for l in range(cycles)]
            a=m(i,k)
            rows.append(dict(case=i,method=k,median_s=a,min_s=min(data),max_s=max(data),mad_s=st.median(abs(y-a) for y in data),
              pct_current=100*a/m(i,'Current'),pct_change_E82=100*(a/m(i,'E82')-1) if 'E82' in methods else '',
              median_peak_kib=st.median(int(y['peak_KiB']) for y in v if y['method']==k and y['case']==i)))
    sums=[];rates=[]
    for l in range(cycles):
        data={k:sum(t[i,k,l] for i in pts) for k in methods}
        rates.append(dict(cycle=l,**data,**{k+'_pct':100*data[k]/data['Current'] for k in data}))
    for k in methods:
        rng=random.Random(831)
        ratios=[]
        for _ in range(2000):
            ix=rng.choices(range(cycles),k=cycles)
            ratios.append(tot(k,ix)/tot('Current',ix)*100)
        ratios.sort()
        sums.append(dict(scope=cfg['scope'],method=k,points=len(pts),cycles=cycles,median_sum_s=tot(k),
             pct_current=100*tot(k)/tot('Current'),pct_own_current=100*tot(k)/tot('JCurrent') if 'JCurrent'in methods else '',
             pct_change_E82=100*(tot(k)/tot('E82')-1) if 'E82' in methods else '',
             pct_cycle_min=min(z[k+'_pct'] for z in rates),pct_cycle_max=max(z[k+'_pct'] for z in rates),
             resampling05=ratios[99],resampling95=ratios[1899],combined_pct=100*sum(y[k] for y in rates)/sum(y['Current']for y in rates),
             sha256=cfg['hashes'][k]))
    for name,data in [('time',v),('points',rows),('summary',sums),('cycles',rates)]:dump(dest/(name+'.csv'),data)
    (dest/'meta.json').write_text(json.dumps(cfg,indent=2)+'\n')
    for z in sums:print(z['scope'],z['method'],*(round(x,4) for x in [z['median_sum_s'],z['pct_current'],z['resampling05'],z['resampling95']]))
if __name__=='__main__':summarize(*map(Path,sys.argv[1:3]))
