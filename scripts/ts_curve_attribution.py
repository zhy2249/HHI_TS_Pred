#!/usr/bin/env python3
"""Explain the incremental fixed-quality BD change with order-averaged QP-level accounting effects."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction
import io
import json
import math
from pathlib import Path
import subprocess

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r89_bridge import curves
from ts_target_scope import GROUPS,role

ROLES=('one','two','interval','packaging')
MASKS=tuple('mask'+str(i) for i in range(16))
UNIT=32768


def read(path):
    with path.open() as fp:return list(csv.DictReader(fp))


def shares(values):
    # Each subset of size 0 or 3 occurs 6 times, otherwise twice,
    # among the 24 orders. Return 12 times the average marginal.
    if len(values)!=16:raise ValueError('corner count')
    return [sum((values[j+bit]-values[j])*(3 if j.bit_count() in (0,3) else 1)
                for j in range(16) if j&bit==0) for bit in (1,2,4,8)]


def weighted(r):
    return (6*Fraction(r['Y'])+Fraction(r['U'])+Fraction(r['V']))/8


def point_data(source,proof):
    blob=load(source/'identity.json')
    pair={r['name']:r for r in read(source/'paired.csv')}
    existing={(r['name'],int(r['version'])):r for r in read(source/'points.csv')}
    raw=read(source/'knots.csv')
    points=[];summary=[]
    for row in raw:
        name=f"RA_{row['sequence']}_s{row['start']}_n{row['frames']}_q{row['qp']}"
        if role('RA',row['sequence'])!='primary' or int(row['frames'])!=33:raise ValueError('RA C33 only')
        p=pair.pop(name)
        signed=blob['receipts'][name]
        base=int(existing[name,136]['bits'])
        for ver in (136,142):
            item=existing[name,ver]
            sig,path=verify(ROOT/f'runs/ts_r142/fixed/v{ver}'/name)
            if (sha(path.parent/'ok.json')!=signed[str(ver)]['mirror'] or sig['inputs']['version']!=ver or
                sig['outputs']['stream.bin']!=signed[str(ver)]['bitstream'] or
                int(item['same_reconstruction'])!=33 or int(item['bits'])!=base or
                int(item['total'])!=sig['delta'] or int(item['frac_q15'])!=sig['delta_q15']):
                raise ValueError('different evidence')
        a,b,k,h,e,s,d,r=(int(p[f]) for f in ('one','two','renorm','flush','escape','sps','delta','total'))
        before=int(existing[name,136]['total']);after=int(existing[name,142]['total'])
        if (a+b!=d or d!=int(existing[name,142]['frac_q15'])-int(existing[name,136]['frac_q15'])
            or after-before!=r or k+h+e+s!=r or int(p['none'])):raise ValueError('unaccounted price')
        print(0,a,b,k,h,e,s,d,r,before+base,after+base,file=proof)
        v=(a,b,k*UNIT-d,(h+e+s)*UNIT)
        current=float(row['Current'])
        data=dict(sequence=row['sequence'],start=int(row['start']),frames=33,qp=int(row['qp']),
                  Current=current,**{x:float(row[x]) for x in 'YUV'})
        for mask,lab in enumerate(MASKS):
            delta=sum(x for i,x in enumerate(v) if mask&(1<<i))
            data[lab]=current+(current/base)*(before+delta/UNIT)
        for pos,ver in [(0,136),(15,142)]:
            rate=float(row['R'+str(ver)])
            if abs(rate-data[MASKS[pos]])>1e-9:raise ValueError('different rate')
            data[MASKS[pos]]=rate
        points.append(data)
        summary.append(dict(name=name,selected=p['selected'],events=p['events'],bits=base,
                 one_q15=a,two_q15=b,interval_q15=v[2],packaging_bits=h+e+s,total_bits=r))
    if pair:raise ValueError('incomplete coverage')
    return points,summary


def analyze(source,lb,out):
    ledger=io.StringIO()
    knots,detail=point_data(source,ledger)
    witness=[];runs=defaultdict(list)
    for r in curves(knots,witness,MASKS):runs[r['sequence'],r['start']].append(r)
    ref={(r['sequence'],int(r['start']),r['method']):r for r in read(source/'curves.csv')}
    report=[];targets=[]
    for (seq,start),items in runs.items():
        if [r['method'] for r in items]!=list(MASKS):raise ValueError('masks')
        cols=[[Fraction(r[c]) for r in items] for c in 'YUV']
        scale=max(v.denominator for data in cols for v in data)
        cols.append([6*y+u+v for y,u,v in zip(*cols,strict=True)])
        for c,(label,col) in enumerate(zip(('Y','U','V','weighted'),cols,strict=True)):
            values=[int(x*scale) for x in col]
            if any(Fraction(a,scale)!=b for a,b in zip(values,col,strict=True)):raise ValueError('loss of precision')
            gain=shares(values)
            if sum(gain)!=12*(values[-1]-values[0]):raise ValueError('nonlinear accounting')
            print(1,c,*values,*gain,file=ledger)
            den=scale*(8 if c==3 else 1)
            base=values[0]/den;actual=values[-1]/den
            if (abs(base-float(ref[seq,start,'R136'][label]))>1e-10 or
                abs(actual-float(ref[seq,start,'R142'][label]))>1e-10):raise ValueError('endpoints')
            report.append(dict(sequence=seq,start=start,component=label,r136=base,fee_only=values[3]/den,
                r142=actual,delta_pp=actual-base,**{k+'_pp':v/(12*den) for k,v in zip(ROLES,gain,strict=True)}))
    if len(runs)==3:
        low=[r for r in read(lb/'curves.csv') if r['method']=='R82' and r['against']=='Current'
             and int(r['frames'])==32 and GROUPS[r['sequence']]=='C']
        if len(low)!=4 or len({r['sequence'] for r in low})!=4:raise ValueError('LB C')
        missing={r['sequence'] for r in low}-{s for s,_ in runs}
        if len(missing)!=1:raise ValueError('ambiguous missing C sequence')
        threshold=sum(map(weighted,low))
        for method in ('R136','R142'):
            known=[weighted(ref[s,offset,method]) for s,offset in runs]
            needed=threshold-sum(known)
            scale=1
            for a in [*known,threshold,needed]:scale=math.lcm(scale,a.denominator)
            print(2,*(int(scale*x) for x in (*known,threshold,needed)),file=ledger)
            targets.append(dict(version=method,missing=next(iter(missing)),lb_c=float(threshold/4),
                        matched_3_mean=float(sum(known)/3),required_fourth_at_most=float(needed)))
    out.mkdir(exist_ok=True,parents=True)
    info=dict(source=sha(source/'identity.json'),knots=sha(source/'knots.csv'),pair=sha(source/'paired.csv'),
              curves=sha(source/'curves.csv'),lb=sha(lb/'curves.csv'),lean=sha(ROOT/'lean/TSPred/CurveAttribution.lean'),
              scope='Fixed-quality R142 minus R136 effects in percentage points relative to Current. Intermediate rates are accounting hybrids, not coded bitstreams. Only complete RA C33 curves.')
    for name,text,check,expected in [('pchip','\n'.join(witness)+'\n','CheckFixedQuality',
            f'shared_quality_PCHIP_curves={48*len(runs)}'),('ledger',ledger.getvalue(),'CheckCurveAttribution',
            f'points={len(detail)} sequences={len(runs)} thresholds={len(targets)}')]:
        path=out/(name+'.txt')
        publish_text(path,text)
        result=subprocess.check_output(['lake','env','lean','--run',check+'.lean',str(path.resolve())],
                                        cwd=ROOT/'lean',text=True).strip()
        if result!=expected:raise ValueError(result)
        info[name]=dict(checked=result,witness=sha(path),checker=sha(ROOT/'lean'/(check+'.lean')))
    write_csv(out/'points.csv',detail);write_csv(out/'effects.csv',report)
    if targets:write_csv(out/'threshold.csv',targets)
    publish_text(out/'identity.json',json.dumps(info,indent=2)+'\n')
    for r in report:
        if r['component']=='weighted':print(r)
    print(targets)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source','lb','out'):p.add_argument('--'+key,required=True,type=Path)
    a=p.parse_args()
    analyze(a.source.resolve(),a.lb.resolve(),a.out.resolve())
