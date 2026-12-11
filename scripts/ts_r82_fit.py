#!/usr/bin/env python3
"""Price the two-reference occupancy midpoint and test conditional association by exact within-stratum crossing."""
import argparse
from collections import Counter,defaultdict
import csv
from fractions import Fraction
import gzip
import json
from pathlib import Path
import subprocess

import numpy as np
from ts_grid_fit import native_table,TRAIN
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import D,INDEX
from ts_r80_fit import LEAVES,leaf_costs


def cells(directory,name,signature):
    d=directory/name;m=json.loads((d/'ok.json').read_text())
    if sha(d/'ok.json')!=signature or any(sha(d/k)!=v for k,v in m['files'].items()):raise ValueError('different realised support input')
    fine=[]
    with gzip.open(d/'hist.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            p,t,q,band,area,row,valid,drift,model,bit,n=(int(r[k]) for k in ('poc','tid','qp','band','log2_area','row','valid','drift','trend','bit','count'))
            if not valid or not drift:continue
            fine.append((p,t,q,band,area,row,drift,model,bit,n))
    return m,fine


def marginal(fine):
    h=Counter()
    for _,_,_,band,_,row,drift,_,bit,n in fine:h[int(band>=2),int(drift>0),row,bit]+=n
    return h


def train(cases,w,report,out,collector):
    if set(cases)!=set(TRAIN):raise ValueError('the established four development sources are fixed')
    h=Counter();price=native_table();cert=[(0,j,int(v[0]),int(v[1])) for j,v in enumerate(price)]
    for _,fine in cases.values():h.update(marginal(fine))
    cert.extend((1,*k,n) for k,n in sorted(h.items()))
    result=[]
    for k,s in LEAVES:
        costs=leaf_costs(h,price,k,s);j=int(np.argmin(costs));v=(k,s,int(D[j]),int(costs[j]));result.append(v)
        cert.append((2,*v))
    path=w/'fit.txt';publish(path,''.join(' '.join(map(str,r))+'\n' for r in cert))
    proof=subprocess.check_output(['lake','env','lean','--run','CheckTemporalRankFit.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
    out.parent.mkdir(parents=True,exist_ok=True)
    publish(out,json.dumps(dict(method='mean of equally weighted smoothed occupancies; direction for skip is sign(k1-k2); native R69 on absent history or equal counts',
         eligible='POC-1 and POC-2 both active, complete, same geometry; k1 != k2',
         controls=['common adjustment','recent nonzero fraction >= 1/2 on the same sites','older versus recent occupancy'],
         training=list(TRAIN),report=sha(report/'identity.json'),collector=collector,winners=result,certificate=sha(path),proof=proof),indent=2)+'\n')


def analyze(name,case,fit):
    m,fine=case;price=native_table()
    ids={(k,s):list(D).index(d) for k,s,d,_ in fit['winners']}
    def cost(k,s,j,b):return int(price[INDEX[ids[k,s],j],b])
    strata=('R69_row','row_recent_band','row_band_size','row_band_size_QP_TId','row_band_size_QP_TId_GOP')
    groups=[defaultdict(lambda:[0]*4) for _ in strata];native=common=recent=dual=active=0
    for poc,tid,qp,band,area,j,drift,_,b,n in fine:
        u=int(drift>0);native+=n*int(price[j,b]);common+=n*cost(0,0,j,b)
        recent+=n*cost(1,int(band>=2),j,b);dual+=n*cost(2,u,j,b);active+=n
        full=(j,band,area,qp,tid,poc%16)
        for i,k in enumerate((1,2,3,5,6)):groups[i][full[:k]][2*u+b]+=n
    bits=m['native_bits'];out=[]
    for label,table in zip(strata,groups):
        delta=Fraction();mixed=informative=0
        for key,(a,b,c,d) in table.items():
            j=key[0];N=a+b+c+d
            u,v,p,q=(cost(2,s,j,t) for s,t in ((0,0),(0,1),(1,0),(1,1)))
            actual=a*u+b*v+c*p+d*q
            crossed=(a+b)*((a+c)*u+(b+d)*v)+(c+d)*((a+c)*p+(b+d)*q)
            contrast=(a*d-b*c)*(u+q-v-p)
            if N*actual-crossed!=contrast:raise ValueError('conditional integer pairing identity differs')
            delta+=Fraction(contrast,N)
            if (a+b) and (c+d):
                mixed+=N
                if (a+c) and (b+d):informative+=N
        out.append(dict(name=name,stratum=label,groups=len(table),eligible=active,mixed_features=mixed,mixed_features_and_bits=informative,
            actual_minus_crossed_bits=float(delta/32768),within_stratum_rate_pct=float(100*delta/(32768*bits))))
    point=dict(name=name,frames=m['frames'],native_bits=bits,total_gates=m['gates'],eligible=active,pooled_delta_bits=(common-native)/32768,
        recent_control_bits=(recent-native)/32768,two_history_delta_bits=(dual-native)/32768,two_minus_recent_bits=(dual-recent)/32768,
        fractional_change_pct=100*(dual-native)/32768/bits)
    return point,out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('freeze','evaluate'));p.add_argument('--report',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--model',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    desc=json.loads((a.report/'identity.json').read_text());cases={r['name']:cells(w,r['name'],r['receipt']) for r in desc['observations']}
    if a.action=='freeze':train(cases,w,a.report,a.model,desc['collector'])
    fit=json.loads(a.model.read_text())
    if fit['collector']!=desc['collector'] or a.action=='evaluate' and set(cases)&set(fit['training']):raise ValueError('invalid evaluation set')
    points=[];details=[]
    for n,c in cases.items():
        r,stat=analyze(n,c,fit);points.append(r);details.extend(stat)
    write_csv(out/'points.csv',points);write_csv(out/'association.csv',details)
    publish(out/'identity.json',json.dumps(dict(model=sha(a.model),targets=sha(a.report/'identity.json'),scope='same-history R69 fractional price and exact within-stratum feature/bit crossing'),indent=2)+'\n')


if __name__=='__main__':main()
