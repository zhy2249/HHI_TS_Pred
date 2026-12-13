#!/usr/bin/env python3
"""Conditional support experiment. Model selection is frozen on two C-class development points."""
import argparse
from collections import Counter,defaultdict
import json
import math
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import load
from ts_r87_pool import fit,project
from ts_r99_prefix import records
from ts_r113_bet import MANTISSA,advance,blend
from ts_r115_remainder import TRAIN
from ts_r118_selection import check_mirror_inputs,sample
from ts_r120_root import histogram,read
from ts_r121_build import WORK

ARMS=('level','level_mix','shape','shape_mix')


def index(f,k):
    return 5*f+k-1


def level(w,h):
    if w&(w-1) or h&(h-1) or max(w,h)>32:raise ValueError('invalid geometry')
    return (w*h).bit_length()-1


def derive(data):
    hist=defaultdict(lambda:[0,0])
    for name in TRAIN:
        for e in records(data[name][1]):
            f,k,j,y=e[17:21]
            if k:hist[index(f,k),11-level(e[4],e[5]),j][y]+=1
    models=[]
    for i in range(10):
        reg=fit([hist],i,11)
        reg['constant']=[sum(m[l] for m in reg['masses']) for l in (0,1)]
        models.append(reg)
    return models


def adjust(models,arm,f,k,a,j):
    if not k or arm=='raw':return j
    reg=models[index(f,k)]
    mass=reg['constant'] if arm.startswith('level') else reg['pools'][10-a]
    return project(mass,j)


def table(models,arm):
    return str(int(arm.endswith('_mix')))+'\n'+''.join(
        ' '.join(str(adjust(models,arm,f,k,a,j)) for j in range(512))+'\n'
        for f in range(2) for k in range(6) for a in range(11))


def counter(data,models,arm):
    result=Counter()
    scores=Counter()
    for e in records(data):
        f,k,j,y,q,d=e[17:]
        target=adjust(models,arm,f,k,level(e[4],e[5]) if k else 0,j)
        key=e[0],f,k
        if arm.endswith('_mix') and k:
            expected=blend(j,target,scores[key])
            scores[key]=advance(scores[key],PRICE[j][y]-PRICE[target][y])
        else:expected=target
        if q!=expected or d!=PRICE[expected][y]-PRICE[j][y]:raise ValueError(f'changed forecast {e}')
        result.update(events=1,hits=y,changed=int(q!=j),base_q15=PRICE[j][y],delta_q15=d,good=int(d<0),bad=int(d>0))
    return result


def measure(name,work,arm,models):
    return sample(name,work,arm,models,parse=histogram,label='R120 ',serialized=table(models,arm),
            counter=lambda text:counter(text,models,arm))


def parameters(models,fp):
    for q in MANTISSA:print(0,q,file=fp)
    for a,b in PRICE:print(1,a,b,file=fp)
    for model in models:
        denom=math.lcm(*(u+v for u,v in model['pools']))
        print(2,denom,*model['constant'],file=fp)
        for (a,b),(u,v) in zip(model['masses'],model['pools'],strict=True):
            print(3,a,b,denom*u//(u+v),u,v,file=fp)


def witness(name,dev,raw,arms,fp):
    print(4,int(dev),file=fp)
    cells=defaultdict(Counter)
    for items in zip(records(raw),*(records(arms[k]) for k in ARMS),strict=True):
        e=items[0]
        if any(row[:-2]!=e[:-2] for row in items):raise ValueError('changed causal observations')
        poc,serial,c,depth,w,h,lim,en,sbt,bd,ip,si,seen,prev,ci,tid,merge,f,k,j,y,q,d=e
        print(5,*e[:-2],*(x[-2] for x in items[1:]),file=fp)
        if not k:continue
        unit=cells[f,k,level(w,h)]
        unit.update(events=1,hits=y,expected=2*j+1,base=PRICE[j][y],adapted=2*items[-1][-2]+1,
                    changed=int(j!=items[-1][-2]),good=int(items[-1][-1]<0),bad=int(items[-1][-1]>0))
        unit.update({key:it[-1] for key,it in zip(ARMS,items[1:],strict=True)})
    return [dict(name=name,family=f,stage=k,area_log2=a,**s) for (f,k,a),s in sorted(cells.items())]


def main(names,work,out):
    check_mirror_inputs(work)
    names=list(dict.fromkeys([*TRAIN,*names]))
    archive={n:read(n) for n in names}
    models=derive(archive)
    rows=[];cells=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        path=Path(tmp)/'cert'
        with path.open('x') as fp:
            parameters(models,fp)
            for name in names:
                expected=archive[name]
                arms={}
                for arm in ('raw',*ARMS):
                    sums,txt,h=measure(name,work,arm,models)
                    if h!=expected[2] or (arm=='raw' and txt!=expected[1]):raise ValueError('trajectory mismatch')
                    rows.append(sums);arms[arm]=txt
                cells.extend(witness(name,name in TRAIN,arms['raw'],arms,fp))
        status=subprocess.check_output(['lake','env','lean','--run','CheckConditionalSupport.lean',str(path)],
                                        cwd=ROOT/'lean',text=True).strip()
        n=sum(r['events'] for r in rows if r['arm']=='raw')
        charges=[sum(r['delta_q15'] for r in rows if r['arm']==arm) for arm in ARMS]
        if status!='events='+str(n)+' charges='+' '.join(map(str,charges)):raise ValueError(status)
        proof=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows);write_csv(out/'cells.csv',cells)
    meta=dict(training=TRAIN,scope='R114 reconstruction and headers fixed. Arithmetic diagnostic only.',
          models=models,checked=status,proof=proof,source={n:v[0]['receipt'] for n,v in archive.items()},
          checker=sha(ROOT/'lean/CheckConditionalSupport.lean'),binary=sha(work/'mirror/DecoderApp'))
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    main(args.names,args.work.resolve(),args.out.resolve())
