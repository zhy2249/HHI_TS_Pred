"""Sensitivity of a matched-quality rate comparison to a hypothetical change of content.
Bounds are conditional on the stated drift and negative mass. No distributional claim.
"""
import argparse
from math import expm1, log1p, isfinite
from pathlib import Path
from statistics import mean

from ce import CE
from evaluate import check,save
from jcost import rows

def limits(rates, drift, negative):
    # Rate differences and drift in percentage points. The negative mass applies to
    # each of the three quality axes, before 6:1:1 weighting.
    a,b=min(rates)-drift,max(rates)+drift
    if negative==0:return a,b
    check(-100<a<=b and negative>=0,'invalid drift bounds')
    lo=log1p(a/100);hi=log1p(b/100)
    d=negative*(hi-lo)
    return 100*expm1(lo-d),100*expm1(hi+d)

def price(target, rates, neg):
    def upper(d):return mean(limits(r,d,neg)[1] for r in rates)
    if upper(0)>target:return ''
    lo,hi=0.,10.
    check(upper(hi)>target,'drift bracket')
    for _ in range(55):
        mid=(lo+hi)/2
        if upper(mid)>target:hi=mid
        else:lo=mid
    check(abs(upper(lo)-target)<1e-9,'incorrect critical value')
    return lo

def generate(folder):
    points=rows(folder/'CE_points.csv')
    cert=rows(folder/'CE_certificate.csv')
    check(len(points)==56 and len(cert)==14,'CE sample')
    check({r['case'] for r in points}=={s+'_s'+str(skip)+'_q'+str(qp)
          for s,(_,a,b) in CE.items() for skip in [a,b] for qp in (22,27,32,37)},'plan')
    grouped={s:[float(x['rate_pct']) for x in points if x['sequence']==s] for s in CE}
    for r in cert:
        v=grouped[r['sequence']]
        lo,hi=limits(v,0,float(r['negative_mass_max']))
        check(lo-1.e-8<=float(r['actual611'])<=hi+1.e-8,'observed bound')
    examples=[]
    for scope in ['C','E','CE',*CE]:
        names=[s for s,z in CE.items() if (z[0] in scope if scope in ('C','E','CE') else scope==s)]
        rates=[grouped[s] for s in names]
        check(all(len(y)==8 and all(isfinite(p) for p in y) for y in rates),'point inventory')
        for neg in (0.,0.1,0.25):
            critical=price(-.2,rates,neg)
            for drift in (0.,.05,.10,.15,.20):
                lo,hi=zip(*(limits(r,drift,neg) for r in rates))
                examples.append(dict(scope=scope,n_titles=len(names),negative_mass=neg,drift_pp=drift,
                  low_bound_pct=mean(lo),high_bound_pct=mean(hi),upper_le_target=int(mean(hi)<=-.2),
                  critical_uniform_drift_pp=critical))
    save(folder/'sensitivity.csv',examples)
    for v in examples:
        if v['scope']=='CE' and v['drift_pp']==0:print('conditional envelope',v)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--report',required=True,type=Path)
    generate(a.parse_args().report)
