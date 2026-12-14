#!/usr/bin/env python3
"""Conditional sensitivity at fixed quality and fixed Current rates. No interpolation of missing QPs or claim of a population interval."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_fixed_analyze import bd_rate
from ts_target_scope import role


def read(path):
    with path.open() as fp:return list(csv.DictReader(fp))


def load_signed(folder,version,frames):
    receipts=load(folder/'identity.json')['receipts']
    pts={r['name']:r for r in read(folder/'points.csv') if int(r['version'])==version}
    rows={}
    for x in read(folder/'knots.csv'):
        seq=x['sequence'];start=int(x['start']);q=int(x['qp'])
        if role('RA',seq) not in ('primary','supplementary') or int(x['frames'])!=frames:
            raise ValueError('wrong cohort')
        name=f'RA_{seq}_s{start}_n{frames}_q{q}'
        info=pts[name];proof=receipts[name][str(version)]
        p=ROOT/f'runs/ts_r{version}/fixed/v{version}'/name
        signed,_=verify(p)
        if (sha(p/'ok.json')!=proof['mirror'] or proof['bitstream']!=signed['outputs']['stream.bin'] or
            int(info['same_reconstruction'])!=frames or int(info['bits'])!=signed['base_bits'] or
            int(info['total'])!=signed['delta'] or int(info['frac_q15'])!=signed['delta_q15']):
            raise ValueError('point identity')
        for col,fee in (('',signed['delta']),('pred',signed['delta_q15']/32768+int(info['sps']))):
            if abs(float(x[f'R{version}'+col])/float(x['Current'])-(1+fee/signed['base_bits']))>1e-12:
                raise ValueError('ratio')
        k=(seq,start,q)
        if k in rows:raise ValueError('duplicate')
        rows[k]=x
    if len(rows)!=len(pts):raise ValueError('missing knots')
    return rows


def audit(short,long,extra,lowdelay,out,version):
    v='R'+str(version)
    ra=load_signed(short,version,33)
    extended=load_signed(long,version,65)
    more=load_signed(extra,version,33)
    if len(extended)!=1:raise ValueError('one paired duration required')
    key,row=next(iter(extended.items()))
    if key!=('BQMall',256,37):raise ValueError('unregistered holdout')
    def ratio(r):
        return math.log(float(r[v])/float(r['Current']))
    shift=ratio(row)-ratio(ra[key])
    g=abs(shift)
    curves=defaultdict(list)
    for (s,start,qp),point in ra.items():curves[s,start].append(point)
    eligible={k:r for k,r in curves.items() if sorted(int(v['qp']) for v in r)==[22,27,32,37]}
    # Once a transfer sequence has a complete curve, do not use its
    # own knot errors to set the envelope for that same curve.
    used={'BQMall','BasketballDrill'}|{s for s,_ in eligible}
    outside={k:r for k,r in {**ra,**more}.items() if k[0] not in used}
    if not outside:raise ValueError('separate pricing witnesses required')
    arith=max(abs(math.log(float(r[v])/float(r[v+'pred']))) for r in outside.values())
    lb={(r['sequence'],int(r['start'])):float(r['weighted']) for r in read(lowdelay/'curves.csv')
        if r['method']=='R82' and r['against']=='Current' and int(r['frames'])==32 and role('LB',r['sequence'])=='primary'}
    prior={(r['sequence'],int(r['start'])):r for r in read(short/'curves.csv') if r['method']==v}
    if set(eligible)!=set(prior) or not eligible:raise ValueError('coverage')
    raw=[];witness=[]
    for key,run in eligible.items():
        for scenario,col,margin in (('fee_transfer',v+'pred',arith),('duration_stress',v,g)):
            for component in 'YUV':
                vals=sorted((float(r[component]),float(r['Current']),float(r[col])) for r in run)
                x,b,t=zip(*vals)
                answer=bd_rate(list(zip(x,b)),list(zip(x,t)))[0]
                if col==v and abs(answer-float(prior[key][component]))>1e-8:
                    raise ValueError('integral mismatch')
                inputs=(*x,*map(math.log,b),*map(math.log,t),margin)
                witness.append(' '.join(str(i) for n in inputs for i in n.as_integer_ratio()))
                raw.append(dict(sequence=key[0],start=key[1],method=v,component=component,scenario=scenario,log_cap=margin,nominal=answer))
    out.mkdir(exist_ok=True,parents=True)
    proof=out/'exact.txt'
    publish_text(proof,'\n'.join(witness)+'\n')
    check=subprocess.check_output(['lake','env','lean','--run','CheckCurveEnvelope.lean',str(proof.resolve())],
                                   cwd=ROOT/'lean',text=True).splitlines()
    for r,answer in zip(raw,check,strict=True):
        count,*t=map(int,answer.split())
        mid,a,b=[100*math.expm1(float(Fraction(x,y))) for x,y in zip(t[::2],t[1::2],strict=True)]
        if count!=256 or not a<=mid<=b or abs(mid-r['nominal'])>1e-8:raise ValueError('failed enclosure')
        r.update(lower=a,upper=b)
    combined=[]
    for s,start in eligible:
        for scenario in ('fee_transfer','duration_stress'):
            d={r['component']:r for r in raw if (r['sequence'],r['start'],r['scenario'])==(s,start,scenario)}
            vals={f:(6*d['Y'][f]+d['U'][f]+d['V'][f])/8 for f in ('nominal','lower','upper')}
            matched=lb[s,start]
            combined.append(dict(sequence=s,start=start,method=v,scenario=scenario,**vals,matched_LB=matched,
                                 worst_margin_pp=vals['upper']-matched))
    totals=[]
    for scenario in ('fee_transfer','duration_stress'):
        r=[x for x in combined if x['scenario']==scenario]
        totals.append(dict(scenario=scenario,matched=len(r),**{f:sum(t[f] for t in r)/len(r)
                  for f in ('nominal','lower','upper','matched_LB','worst_margin_pp')}))
    write_csv(out/'components.csv',raw);write_csv(out/'weighted.csv',combined);write_csv(out/'scenarios.csv',totals)
    meta=dict(method=v,scope='Fixed quality and anchor log-rate knots. Stress over four independent ordinate errors, no forecast of unseen videos or statistical confidence. The paired BQMall interval overlaps.',
        receipts={str(p.relative_to(ROOT)):sha(p/'identity.json') for p in (short,long,extra,lowdelay)},
        theory=sha(ROOT/'lean/TSPred/CurveEnvelope.lean'),checker=sha(ROOT/'lean/CheckCurveEnvelope.lean'),
        proof=sha(proof),log_shift=shift,external_log_cap=arith,external_points=len(outside),boxes=256*len(raw))
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(totals)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('short','long','extra','lb','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--version',type=int,choices=(123,126,131,136,142),required=True)
    a=p.parse_args()
    audit(a.short.resolve(),a.long.resolve(),a.extra.resolve(),a.lb.resolve(),a.out.resolve(),a.version)
