#!/usr/bin/env python3
"""Fixed-reconstruction bridge from local costs to per-picture rate, GOP transfer and four-QP PCHIP."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_fixed_analyze import bd_rate, self_test, pchip_integral
from ts_r20_results import write_csv
from ts_r20_window import ROOT, sha
from ts_r85_ledger import quality
from ts_r85_point import verify
from ts_r85_verify import paired
from ts_r86_probe import WORK as E
from ts_r87_wire import WORK as S
from ts_r89_probe import WORK as G
from ts_r89_wire import report

FIELDS=('frac_q15','interval_q15','renorm','flush','escape','sps')


def pictures(name,witness):
    point,receipts=report(name)
    a,orig,signature,_,rd=paired(name,'reference')
    _,_,_,_,b=paired(name,'r82')
    fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',next(Path(p) for p in signature['inputs']
            if p.endswith('/'+signature['sequence']+'.cfg')).read_text(),re.M)[1])
    _,yuv=quality(orig,len(rd),rd)
    layers=[]
    for work in (E,S,G):
        meta,path=verify(work/'wire'/name)
        with (path/'pictures.csv').open() as f:
            rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
        if [x['poc'] for x in rows]!=list(rd):
            raise ValueError('different display indices in coding order')
        layers.append(rows)
    details=[]
    for i,poc in enumerate(rd):
        ref=int(rd[poc][0])
        base=int(b[poc][0])
        curr=base
        terms=[layer[i] for layer in layers]
        for entry in terms:
            if entry['base_bits']!=curr:
                raise ValueError((name,poc,curr,entry['base_bits']))
            curr+=entry['total']
        print(ref,base,curr,*(e[k] for e in terms for k in FIELDS),file=witness)
        f,t,k,u,v,h=[sum(e[key] for e in terms) for key in FIELDS]
        if curr!=base+k+u+v+h:
            raise ValueError('charge discrepancy')
        details.append(dict(name=name,index=i,poc=poc,gop=(poc+31)//32,anchor=ref,r82=base,
                fractional_q15=f,interval_error_q15=t-f,renormalization_error_q15=32768*k-t,
                flush=u,escape=v,sps=h,delta=curr-ref,
                predicted_delta=base-ref+f/32768,error_bits=curr-base-f/32768))
    if sum(x['delta'] for x in details)!=point['delta89']:
        raise ValueError('file mismatch')
    ratio=fps/len(rd)/1000
    current=point['current_bits']
    rate=lambda delta:(current+delta)*ratio
    predicted=sum(r['predicted_delta'] for r in details)
    actual=sum(r['delta'] for r in details)
    knot=dict(name=name,sequence=signature['sequence'],start=signature['start'],frames=len(rd),
        qp=signature['qp'],fps=fps,**yuv,Current=rate(0),R82=rate(point['delta82']),
        R85=rate(point['delta85']),R86=rate(point['delta86']),R87=rate(point['delta87']),
        R89pred=rate(predicted),R89=rate(actual),predicted_delta_bits=predicted,actual_delta_bits=actual,
        error_pp=100*(actual-predicted)/current,normal=point['writer89'])
    return details,knot,receipts


def curves(knots,witness,roles=('R82','R85','R86','R87','R89pred','R89')):
    self_test()
    groups={}
    for p in knots:
        key=(p['sequence'],p['start'],p['frames'])
        groups.setdefault(key,[]).append(p)
    for (sequence,start,frames),data in groups.items():
        if len(data)!=4 or sorted(x['qp'] for x in data)!=[22,27,32,37]:
            continue
        for role in roles:
            out=dict(sequence=sequence,start=start,frames=frames,against='Current',method=role)
            for c in 'YUV':
                x,y,z=zip(*sorted((r[c],r['Current'],r[role]) for r in data))
                ans=bd_rate(list(zip(x,y)),list(zip(x,z)))[0]
                aa,bb=list(map(math.log,y)),list(map(math.log,z))
                diff=(pchip_integral(x,bb,x[0],x[-1])-pchip_integral(x,aa,x[0],x[-1]))/(x[-1]-x[0])
                if abs(100*math.expm1(diff)-ans)>1e-8:
                    raise ValueError('curve mismatch')
                witness.append(' '.join(str(v) for val in (*x,*aa,*bb,diff) for v in val.as_integer_ratio()))
                out[c]=ans
            out['weighted']=(6*out['Y']+out['U']+out['V'])/8
            yield out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    if len(set(a.names))!=len(a.names):
        raise ValueError('duplicate sample')
    detail=[];rows=[];strata=[];receipts={}
    with tempfile.TemporaryDirectory(dir=G) as tmp:
        witness=Path(tmp)/'witness'
        with witness.open('x') as f:
            for n in a.names:
                d,k,receipts[n]=pictures(n,f)
                detail.extend(d);rows.append(k)
                gops=[]
                for g in sorted({v['gop'] for v in d}):
                    phase=[v for v in d if v['gop']==g]
                    sums={key:sum(v[key] for v in phase) for key in
                          ('anchor','r82','fractional_q15','interval_error_q15','renormalization_error_q15','flush','escape','sps','delta')}
                    gops.append(sums)
                    strata.append(dict(name=n,gop=g,pictures=len(phase),**sums,percent=100*sums['delta']/sums['anchor']))
                if len(gops)==3:
                    zero,one,two=gops
                    extrap=lambda key:zero[key]+2*one[key]
                    # One fixed lambda-normalized price per picture. Predict
                    # a second GOP without reading its symbols or anchor bits.
                    receipts[n]['repeat_gop_forecast_pct']=100*extrap('delta')/extrap('anchor')
                    receipts[n]['observed_two_gop_pct']=100*sum(x['delta'] for x in gops)/sum(x['anchor'] for x in gops)
        check=subprocess.check_output(['lake','env','lean','--run','CheckWindowCharge.lean',str(witness)],
                                      cwd=ROOT/'lean',text=True).strip()
        if check!=f"pictures={len(detail)} total_bits={sum(r['delta'] for r in detail)}":
            raise ValueError(check)
        proof=dict(result=check,inputs=sha(witness),checker=sha(ROOT/'lean/CheckWindowCharge.lean'),
                   model=sha(ROOT/'lean/TSPred/WindowCharge.lean'))
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    write_csv(a.out/'pictures.csv',detail)
    write_csv(a.out/'gops.csv',strata)
    witness=[]
    results=list(curves(rows,witness))
    if results:
        rational=a.out/'exact_inputs.txt'
        publish_text(rational,'\n'.join(witness)+'\n')
        count=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(rational.resolve())],
                                      cwd=ROOT/'lean',text=True).strip()
        if count!=f'shared_quality_PCHIP_curves={3*len(results)}':
            raise ValueError(count)
        publish_text(a.out/'curve_checks.json',json.dumps(dict(result=count,inputs=sha(rational),
                  bound='1e-10 in mean log rate, exact ratios of supplied binary64 knots'),indent=2)+'\n')
        write_csv(a.out/'curves.csv',results)
    publish_text(a.out/'identity.json',json.dumps(dict(receipts=receipts,proof=proof,
                 mean_abs_error_pp=statistics.mean(abs(v['error_pp']) for v in rows),
                 scope='paired windows only, RD curves only when four QPs exist; all rates in kbps'),
                 indent=2)+'\n')
    print(check,len(results),'curves')


if __name__=='__main__':
    main()
