#!/usr/bin/env python3
"""Compare an observed coding point with its four-QP reference at each actual component quality."""
import argparse
import csv
import json
import math
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_fixed_analyze import pchip_integral
from ts_fixed_quality_bridge import value
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def point(x,y,q):
    if q<x[0] or q>x[-1]:return None
    k=next(i for i in range(len(x)-1) if x[i]<=q<=x[i+1])
    if q==x[k] or q==x[k+1]:
        # At an interior knot use the wider adjacent interval, without crossing it.
        j=x.index(q);options=[]
        if j:options.append(x[j-1]-q)
        if j+1<len(x):options.append(x[j+1]-q)
        space=max(options,key=abs)
    else:space=max((x[k]-q,x[k+1]-q),key=abs)
    h=space/5
    def primitive(t):
        return pchip_integral(x,y,q,q+t) if t>0 else -pchip_integral(x,y,q+t,q)
    return (48*primitive(h)-36*primitive(2*h)+16*primitive(3*h)-3*primitive(4*h))/(12*h)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--reference',type=Path,nargs=4,required=True)
    p.add_argument('--active',type=Path,nargs='+',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);base={};group=None;signatures={}
    for directory in a.reference:
        m,d=read_arm(directory,'reference');s=m['signature'];key=(s['sequence'],s['start'],s['frames'])
        if group and key!=group:raise ValueError('unmatched reference geometry')
        group=key;base[s['qp']]=check_log(d/'encode.log',32,False,False)[1];signatures[s['qp']]=sha(d/'stream.bin')
    if set(base)!={22,27,32,37}:raise ValueError('missing reference QP')
    results=[];active_ids=[]
    for arm in a.active:
        v=json.loads((arm/'ok.json').read_text());d=arm/v['attempt'];case=v['identity']['name'];ref=read_arm(folder(case),'reference')[0]['signature'];qp=ref['qp']
        if (ref['sequence'],ref['start'],v['identity']['frames'])!=group or v['identity']['anchor']!=signatures[qp]:raise ValueError('wrong active knot')
        if any(sha(d/k)!=h for k,h in v['outputs'].items()):raise ValueError('active output changed')
        dec=check_log(d/'decode.log',32,True,True)[0];en,test=check_log(d/'encode.log',32,False,True)
        if dec!=en:raise ValueError('active reconstruction mismatch')
        active_ids.append(sha(arm/'ok.json'))
        for first in (0,1,9):
            def knot(rd):
                z=[x for i,x in rd.items() if i>=first]
                return [sum(int(x[0]) for x in z)/len(z),*[sum(value(x[c+1]) for x in z)/len(z) for c in range(3)]]
            measured=knot(test);knots={k:knot(rd) for k,rd in base.items()};orig=knots[qp];vals=[]
            for i,c in enumerate('YUV',1):
                curve=sorted((x[i],math.log(x[0])) for x in knots.values());xs,ys=map(list,zip(*curve))
                if any(b<=a for a,b in zip(xs,xs[1:])) or any(b<=a for a,b in zip(ys,ys[1:])):raise ValueError('invalid reference PCHIP')
                if any(abs(point(xs,ys,x)-y)>1e-8 for x,y in curve):raise ValueError('PCHIP knots not reproduced')
                predicted=point(xs,ys,measured[i]);shift=100*math.expm1(math.log(measured[0])-predicted) if predicted is not None else None
                vals.append(shift);results.append(dict(name=case,first_poc=first,component=c,anchor_bits_per_pic=orig[0],test_bits_per_pic=measured[0],
                  anchor_mean_dB=orig[i],test_mean_dB=measured[i],raw_rate_pct=100*(measured[0]/orig[0]-1),local_equal_quality_pct=shift))
            results.append(dict(name=case,first_poc=first,component='6:1:1',anchor_bits_per_pic=orig[0],test_bits_per_pic=measured[0],
                  anchor_mean_dB='',test_mean_dB='',raw_rate_pct=100*(measured[0]/orig[0]-1),
                  local_equal_quality_pct=(6*vals[0]+vals[1]+vals[2])/8 if all(v is not None for v in vals) else None))
    write_csv(out/'points.csv',results);publish(out/'identity.json',json.dumps(dict(scope='local equal-quality rate at observed QP; no four-point candidate BD',
          references=signatures,active=active_ids),indent=2)+'\n')


if __name__=='__main__':main()
