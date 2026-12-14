#!/usr/bin/env python3
"""Verify the causal R142 feedback, controls and emitted arithmetic bytes on sealed R136 streams."""
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r99_prefix import records
from ts_r113_bet import MANTISSA,advance,blend
from ts_r118_selection import sample
from ts_r136_observe import WORK as R136
from ts_r139_breaks import PRICE,SOURCE,key,read
from ts_r141_regret import tables
from ts_r142_build import WORK
from ts_r142_mix import ARMS as GATES,measure
from ts_observer_sources import original_inputs

ARMS=('raw','restored','robust',*GATES)


def freeze():
    p=SOURCE/'r139_breaks/first/identity.json'
    model=load(p)
    info=load(SOURCE/'r141_regret/first/identity.json')
    later=load(SOURCE/'r142_mix/first/identity.json')
    if (info['source']!=sha(p) or info['checker']!=sha(ROOT/'lean/CheckBorderRegret.lean') or
        later['checker']!=sha(ROOT/'lean/CheckBorderMix.lean') or
        later['prior']!=sha(SOURCE/'r141_regret/first/identity.json')):
        raise ValueError('controls have changed')
    tab,rows=tables(model['weights'])
    return model,tab,rows


def states(text,cell=None):
    seq=[]
    for r in records(text):
        poc,i,x,y,w,h,l,t,k,j,m,b,c,u,v,y0,q,d=r
        if (min(x,y)<0 or min(w,h)<1 or (l<0)!=(x==0) or (t<0)!=(y==0)
            or not 0<=j<512 or not 0<=q<512 or y0 not in (0,1) or i!=25+k or
            max(key(l,t,k)[1],0)!=m or PRICE[q][y0]-PRICE[j][y0]!=d):
            raise ValueError('invalid R142 state')
        seq.append((poc,i,x,y,w,h,l,t,k,j,y0))
    if not seq:raise ValueError('empty observer')
    return seq


def check(text,tab,mode):
    last=None;out=Counter()
    for poc,_,_,_,_,_,l,t,k,j,m,b,c,u,v,y,q,d in records(text):
        if last!=poc:last=poc;bank=Counter()
        if (b,c)!=((j,j) if not m else tab[m-1][j][:2]):raise ValueError('experts')
        # Inactive k=0 events inspect the first score without updating it.
        idx=int(mode in (4,6) and k==2)
        a=c if mode>=5 else j
        r=(j,b,c)[mode] if mode<3 else blend(a,b,bank[idx])
        if bank[idx]!=u or r!=q:raise ValueError('decision')
        if mode>=3 and m:bank[idx]=advance(bank[idx],PRICE[a][y]-PRICE[b][y])
        if bank[idx]!=v:raise ValueError('feedback')
        out.update(events=1,hits=y,changed=int(q!=j),base_q15=PRICE[j][y],delta_q15=d,
                   good=int(d<0),bad=int(d>0))
    return out


def replay(name,arm,tab,work=WORK):
    mode=ARMS.index(arm)
    serialized=str(mode)+'\n'+''.join(' '.join(str(z[i]) for z in row)+'\n' for i in range(2) for row in tab)
    return sample(name,work,arm,version=136,label='R142 ',serialized=serialized,parse=states,
                  counter=lambda data:check(data,tab,mode))


def verify_prior(name,raw):
    _,path=verify(R136/'fixed/v136'/name)
    base=records(gzip.decompress((path/'borders.gz').read_bytes()).decode())
    for state,r in zip(raw,base,strict=True):
        if state!=(*r[:9],r[-2],r[-3]):raise ValueError('different geometry, label or R136 row')


def audit(names,out):
    if not names or len(names)!=len(set(names)):raise ValueError('empty or repeated names')
    original_inputs(load(WORK/'mirror/build.json'),'79cb806',
        ['source/Lib/CommonLib/TsBorderOdds.h','source/Lib/CommonLib/TsTemporalEvidence.h',
         'source/Lib/CommonLib/TsTemporal.h','source/Lib/DecoderLib/CABACReader.cpp','scripts/ts_r85_mirror.py'])
    model,tab,rows=freeze()
    with (SOURCE/'r142_mix/first/points.csv').open() as f:
        prior={r['name']:r for r in csv.DictReader(f)}
    points=[];costs=[]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        trace=Path(tmp)/'inputs'
        with trace.open('x') as f:
            for a,b in PRICE:print(0,a,b,file=f)
            print(1,*MANTISSA,file=f);print(2,*model['model'],file=f)
            for r in rows:print(3,*(r[k] for k in ('votes','j','alternative','choice')),file=f)
            for name in names:
                events,_=read(name)
                ref,_=measure(name,events,tab,f)
                costs.append(ref)
                for arm in ARMS:
                    pt,_,seq=replay(name,arm,tab)
                    if arm=='raw':
                        base=seq
                        verify_prior(name,seq)
                    if seq!=base or pt['delta_q15']!=ref.get(arm,0):raise ValueError('row or fee difference')
                    if name in prior and int(prior[name].get(arm,0))!=pt['delta_q15']:
                        raise ValueError('different diagnostic')
                    if pt['total']!=pt['renorm']+pt['flush']+pt['escape']:raise ValueError('packet sum')
                    pt.update(initial=int(name in prior))
                    points.append(pt)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckBorderMix.lean',str(trace)],
                                         cwd=ROOT/'lean',text=True).strip()
        n=sum(r['pictures'] for r in costs);active=sum(r['active'] for r in costs)
        if checked!=f'pictures={n} active={active} fees='+' '.join(str(sum(r[k] for r in costs)) for k in GATES):
            raise ValueError('Lean feedback')
        proof=sha(trace)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'prices.csv',costs)
    meta=dict(checked=checked,proof=proof,checker=sha(ROOT/'lean/CheckBorderMix.lean'),
              mirror=sha(WORK/'mirror/build.json'),initial=sha(SOURCE/'r142_mix/first/identity.json'),
              scope='Fixed R136 decisions and header, no production decoder claimed. New transfers marked initial=0.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(checked)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
