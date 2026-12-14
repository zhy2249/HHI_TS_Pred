#!/usr/bin/env python3
"""Price closed-form border models on the actual R131 arithmetic trajectory, including guard bytes and NAL escapes."""
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import verify,load
from ts_r99_prefix import records
from ts_r118_selection import sample
from ts_r131_observe import WORK as R131
from ts_r134_build import WORK
from ts_r135_joint import SOURCE,TRAIN,read,model,index,header,measure,check,PRICE,predict
from ts_observer_sources import original_inputs

ARMS=('raw','trials','along','sum','joint')
FROZEN=SOURCE/'r135_joint/c9'


def frozen():
    banks,m=model({n:read(n) for n in TRAIN})
    signed=load(FROZEN/'identity.json')
    if (any(v!=signed[k] for k,v in json.loads(json.dumps(m)).items()) or
        signed['checker']!=sha(ROOT/'lean/CheckJointBorder.lean') or
        signed['lean']!=sha(ROOT/'lean/TSPred/JointBorder.lean')):
        raise ValueError('different model')
    return banks,m


def unpack(txt,cell=None):
    out=[]
    for row in records(txt):
        poc,i,x,y,w,h,l,t,k,j,b,q,fee=row
        if (not 0<=poc<=64 or i!=25+k or min(x,y)<0 or min(w,h)<1 or w*h>1024
            or not -1<=l<=3 or not -1<=t<=3 or (l<0)!=(x==0) or (t<0)!=(y==0)
            or not 0<=k<=2 or not 0<=j<512 or not 0<=q<512 or b not in (0,1)
            or PRICE[q][b]-PRICE[j][b]!=fee):raise ValueError('invalid pricing trace')
        out.append(row[:-2])
    if not out:raise ValueError('missing skip bins')
    return out


def price(txt,tab):
    s=Counter()
    for poc,i,x,y,w,h,l,t,k,j,b,q,fee in records(txt):
        if q!=predict(j,tab[index(l,t,k)],1):raise ValueError('arithmetic row')
        s.update(events=1,hits=b,changed=int(q!=j),base_q15=PRICE[j][b],delta_q15=fee,
                 good=int(fee<0),bad=int(fee>0))
    return s


def replay(name,arm,tab,work=WORK):
    return sample(name,work,arm,version=131,label='R134 ',serialized=' '.join(map(str,tab))+'\n',
                  parse=unpack,counter=lambda txt:price(txt,tab))


def match(name,raw):
    sig,path=verify(R131/'fixed/v131'/name)
    rows=records(gzip.decompress((path/'footprint.gz').read_bytes()).decode())
    result=[];fees=Counter();pop=Counter()
    for x0,y0 in zip(raw,rows,strict=True):
        poc,i,x,y,w,h,l,t,k,j,b=x0
        if (poc,i,x,y,w,h,b,j)!=(y0[0],*y0[2:7],y0[-3],y0[-2]):
            raise ValueError('different source event')
        result.append((poc,l,t,k,j,b))
        pop[poc]+=1;fees[poc]+=PRICE[j][b]
    with (path/'pictures.csv').open() as f:order=[int(r['poc']) for r in csv.DictReader(f)]
    expected={order[i]:(n,v) for i,arm,k,n,_,v,*_ in (list(map(int,t.split()[1:]))
           for t in (path/'account.log').read_text().splitlines() if t.startswith('R78_P ')) if arm==28 and k==5}
    if sig['frames']!=len(order) or {p:(pop[p],fees[p]) for p in pop}!=expected:
        raise ValueError('missing pictures')
    return result


def audit(names,out,work=WORK):
    if len(names)!=len(set(names)) or not set(TRAIN)<=set(names):
        raise ValueError('duplicate or unmet training coverage')
    original_inputs(load(work/'mirror/build.json'),'1c8ff74',
        ['source/Lib/CommonLib/TsBracketOdds.h','source/Lib/CommonLib/TsTemporal.h',
         'source/Lib/DecoderLib/CABACReader.cpp','scripts/ts_r85_mirror.py'])
    banks,m=frozen()
    rows=[];parts=[];terms=[]
    known=load(FROZEN/'identity.json')['receipts']
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        path=Path(tmp)/'trace'
        with path.open('x') as f:
            header(f,banks,m)
            for name in names:
                for arm in ARMS:
                    s,_,trace=replay(name,arm,m['tables'][arm],work)
                    if arm=='raw':
                        base=trace
                        events=match(name,trace)
                        if name in known and read(name)!=(events,known[name]):
                            raise ValueError('changed observations')
                        charges,detail=measure(f,name,events,m)
                        terms.append(charges);parts+=detail
                    if trace!=base or charges[arm]!=s['delta_q15'] or charges['base_q15']!=s['base_q15']:
                        raise ValueError('wrong price or events')
                    if s['total']!=s['renorm']+s['flush']+s['escape']:raise ValueError('accounting')
                    s.update(prior=int(name in known),local_pct=100*s['delta_q15']/(s['anchor_bits']*32768),
                             packet_pct=100*s['total']/s['anchor_bits'])
                    rows.append(s)
        receipt=check(path,terms)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows);write_csv(out/'parts.csv',parts)
    receipt.update(source=sha(FROZEN/'identity.json'),mirror=sha(work/'mirror/build.json'),
        arms=ARMS,scope='Fixed R131 header, decision and reconstruction. Arithmetic replay only, no independent candidate decode.')
    publish_text(out/'identity.json',json.dumps(receipt,indent=2)+'\n')
    print(receipt['checked'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve(),a.work.resolve())
