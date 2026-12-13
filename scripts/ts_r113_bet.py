#!/usr/bin/env python3
"""Compare spatial-only and bracket-plus-edge with causal directional mixing, with fixed R109 decisions."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import re
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import load
from ts_r86_boundary import adjust,BASE
from ts_r112_bracket import WORK as INPUT,SOURCE,R86,stream,by_picture

WORK=ROOT/'runs/ts_r113'
MANTISSA=list(map(int,re.findall(r'\d+',(ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h').read_text().split(
    'mantissa={',1)[1].split('};',1)[0])))
W=1<<24


def blend(base,child,score):
    if base==child:return base
    if abs(score)>=25*32768:minor=0
    else:
        z=(abs(score)+128)//256
        d=W+(MANTISSA[z%128]<<(z//128))
        minor=(W*W+d//2)//d
    w=minor if score<0 else W-minor
    return ((W-w)*base+w*child+W//2+W//128)//W


def advance(s,d):
    return min(2**63-1,max(-2**63,s+d))


def observations(name,bias=0):
    m=load(R86/'model/identity.json')['masses'][-1]
    ps=Counter();ls=Counter()
    for e,g,ctx,off,bracket,full in stream(name):
        base=adjust(m,e.row,off)
        if e.poc<0 or e.poc>64 or e.tid<0 or e.tid>=6:raise ValueError('key domain')
        dr=int(base<full)
        ip=(e.poc,dr)
        il=(max(e.poc-1,0)//32,e.tid,dr)
        if il not in ls:ls[il]=bias
        p=blend(base,full,ps[ip])
        l=blend(base,full,ls[il])
        yield e,g,off,bracket,base,full,p,l,ps[ip],ls[il]
        d=PRICE[base][e.bit]-PRICE[full][e.bit]
        ps[ip]=advance(ps[ip],d)
        ls[il]=advance(ls[il],d)


def score(name,fp,bias=0):
    print(3,file=fp)
    data=defaultdict(Counter)
    gops=defaultdict(Counter)
    original=Counter()
    for e,g,off,a,b,c,p,l,s,t in observations(name,bias):
        y=e.bit
        raw=PRICE[e.row][y]
        mid=PRICE[a][y]
        base=PRICE[b][y]
        full=PRICE[c][y]
        sign='up' if c>b else 'down' if c<b else 'unchanged'
        original[e.poc]+=full
        delta=dict(events=1,changes=int(b!=c),bracket=mid-raw,edge=base-raw,
                   interaction=full-mid-base+raw,full=full-raw,bypass=base-full,
                   picture=PRICE[p][y]-full,layer=PRICE[l][y]-full,
                   pic_changed=p!=c,layer_changed=l!=c)
        data[sign].update(delta)
        gops[max(e.poc-1,0)//32+1].update(events=1,changed=int(l!=c),
            layer_q15=delta['layer'],picture_equal_prior_q15=delta['picture'])
        print(4,e.poc,e.tid,g,off,e.row,y,a,b,c,p,l,s,t,file=fp)
    true=by_picture(name,109)
    if dict(original)!={poc:r[28] for poc,r in true.items()}:raise ValueError('not R109 skip stream')
    totals=Counter()
    for group in data.values():totals.update(group)
    if totals['bracket']+totals['edge']+totals['interaction']!=totals['full']:
        raise ValueError('skip decomposition')
    row=dict(name=name,**totals,r109=sha(SOURCE/'v109'/name/'ok.json'),trace=sha(INPUT/'trace'/name/'ok.json'))
    print(name,*[round(row[k]/32768,2) for k in ('bypass','picture','layer')],flush=True)
    return (row,[dict(name=name,direction=label,**r) for label,r in data.items()],
            [dict(name=name,gop=key,**r) for key,r in gops.items()])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--budget',action='store_true',help='R114, 32:1 initial odds on the original layer predictor')
    a=p.parse_args()
    if len(set(a.names))!=len(a.names):p.error('duplicate')
    rows=[];bands=[];gops=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'proof'
        with path.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            for x,y in load(BASE)['masses']:print(1,x,y,file=fp)
            print(2,*load(R86/'model/identity.json')['masses'][-1],file=fp)
            print(5,*MANTISSA,file=fp)
            bias=5*32768 if a.budget else 0
            if bias:print(6,bias,file=fp)
            for name in a.names:
                stats,cells,groups=score(name,fp,bias)
                rows.append(stats);bands.extend(cells);gops.extend(groups)
        status=subprocess.check_output(['lake','env','lean','--run','CheckDirectionalBracket.lean',str(path)],
                                        cwd=ROOT/'lean',text=True).strip()
        expected=' '.join(f'{key}={sum(r[key] for r in rows)}' for key in ('events','bypass','picture','layer'))
        if expected!=status:raise ValueError(status)
        proof=sha(path)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows);write_csv(a.out/'direction.csv',bands)
    if a.budget:write_csv(a.out/'gops.csv',gops)
    publish_text(a.out/'identity.json',json.dumps(dict(lean=status,prior_q15=bias,witness=proof,checker=sha(ROOT/'lean/CheckDirectionalBracket.lean'),
                r85=sha(BASE),r86=sha(R86/'model/identity.json'),units='Q15 relative to R109 for bypass, picture, layer; fractional only'),
                indent=2)+'\n')
    print(status)


if __name__=='__main__':main()
