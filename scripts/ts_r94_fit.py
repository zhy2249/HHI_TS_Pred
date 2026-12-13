#!/usr/bin/env python3
"""Area contrasts paired within picture and chroma context. No parameter sweep."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import TRAIN,PRICE
from ts_r93_exposure import FAMILIES
from ts_r94_ordered import WORK,read


def matched(obs):
    poc=None
    for p,f,n,j,y in obs:
        if p!=poc:
            poc=p
            prev=[None]*3
        t=(n,j,y)
        yield p,f,t,prev[f]
        prev[f]=t


def fit(histograms):
    masses=[[524288,524288] for _ in FAMILIES]
    for events in histograms:
        for _,f,current,old in matched(events):
            if not old or old[0]==current[0]:
                continue
            big,small=sorted((current,old),reverse=True)
            _,a,b=big
            _,x,y=small
            masses[f][0]+=b*(1023-2*a)*(1-y)*(2*x+1)
            masses[f][1]+=(1-b)*(2*a+1)*y*(1023-2*x)
    return masses


def threshold(a,b,j):
    lo,hi=0,512
    while lo+1<hi:
        m=(lo+hi)//2
        if b*((1023-2*j)*m)**2<=a*((2*j+1)*(512-m))**2:
            lo=m
        else:
            hi=m
    return lo


def measure(masses,records,train):
    tables=[[[threshold(a,b,j) for j in range(512)] for a,b in ((v,max(u,v)),(max(u,v),v))]
           for u,v in masses]
    rows=[]
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        witness=Path(folder)/'verify'
        with witness.open('x') as fp:
            for a,b in masses:print(0,a,b,file=fp)
            for a,b in PRICE:print(1,a,b,file=fp)
            for i,model in enumerate(tables):
                for b,v in enumerate(model):
                    for j,q in enumerate(v):
                        print(2,i,b,j,q,file=fp)
            for name,tokens in records.items():
                print(3,file=fp)
                cells=[Counter(events=0,larger=0,smaller=0,changed=0,delta_q15=0) for _ in FAMILIES]
                for p,f,(n,j,y),old in matched(tokens):
                    direction=(n>old[0])-(n<old[0]) if old else 0
                    q=tables[f][int(direction>0)][j] if direction else j
                    cells[f].update(events=1,larger=int(direction>0),smaller=int(direction<0),
                                    changed=int(q!=j),delta_q15=PRICE[q][y]-PRICE[j][y])
                    print(4,int(name in train),p,f,n,j,y,q,file=fp)
                for i,v in enumerate(cells):
                    rows.append(dict(name=name,family=FAMILIES[i],**v))
                print(name,[round(c['delta_q15']/32768,3) for c in cells],flush=True)
        lean=subprocess.check_output(['lake','env','lean','--run','CheckMatchedArea.lean',str(witness)],
                                     cwd=ROOT/'lean',text=True).strip()
        total=sum(r['events'] for r in rows)
        diff=sum(r['delta_q15'] for r in rows)
        if lean!=f'rows={total} delta_q15={diff}':
            raise ValueError('Lean cross-check mismatch')
        proof=dict(check=lean,signature=sha(witness),mass=masses)
    return rows,proof


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    cases={name:read(name) for name in dict.fromkeys([*TRAIN,*a.names])}
    masses=fit([cases[name] for name in TRAIN])
    rows,proof=measure(masses,cases,TRAIN)
    loo=[];checks=[proof]
    for src,other in (TRAIN,TRAIN[::-1]):
        reduced=fit([cases[src]])
        allrows,cert=measure(reduced,{n:cases[n] for n in (src,other)},[src])
        loo.extend(t for t in allrows if t['name']==other)
        checks.append(dict(**cert,source=src))
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    write_csv(a.out/'omit.csv',loo)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,certs=checks,
        sources={n:sha(WORK/'data'/n/'ok.json') for n in cases},checker=sha(ROOT/'lean/CheckMatchedArea.lean'),
        scope='R92 fixed decision integer Q15 only'),indent=2)+'\n')


if __name__=='__main__':
    main()
