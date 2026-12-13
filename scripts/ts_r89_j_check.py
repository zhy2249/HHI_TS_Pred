#!/usr/bin/env python3
"""Reconcile normal writer CTU pairs at all four R89 branches with independent arithmetic replay."""
import argparse
import csv
import json
import math
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import verify
from ts_r85_probe import AREA
from ts_r86_probe import WORK as E
from ts_r87_wire import WORK as S
from ts_r89_probe import WORK as G
from ts_r89_wire import report


def verify_point(name,out):
    point,sigs=report(name)
    if point['writer89']!='normal+repack':
        raise ValueError('need normal R89 receipt')
    m,native=verify(G/'points'/name/'candidate')
    baseline={};joint={};rd={}
    for line in (native/'encode.stderr').read_text().splitlines():
        if not line.startswith(('R85_SEARCH ','R85_FINAL ','R89_FINAL ')):
            continue
        tag,s,t,*rest=line.split()
        key=(int(s),int(t))
        table=dict(R85_SEARCH=rd,R85_FINAL=baseline,R89_FINAL=joint)[tag]
        if key in table:
            raise ValueError('duplicate CTU')
        table[key]=rest
    if not rd or set(rd)!=set(baseline) or set(rd)!=set(joint):
        raise ValueError('incomplete CTU evidence')
    records={}
    for (poc,addr),values in rd.items():
        d,r,scale,j=map(float,values)
        if not math.isclose(j,d*scale+r,rel_tol=1e-12):
            raise ValueError('native RD cost is not additive')
        n,changed,old,edge,b0,b1=map(int,baseline[poc,addr])
        bracket,ne,s0,s1,ng,g0,g1,both0,both1=map(int,joint[poc,addr])
        if (b0,b1,both0,both1)!=(old,edge,old+s0+g0,edge+s1+g1):
            raise ValueError('direct RdCost comparison diverged')
        records[poc,addr]=dict(n=n,bracket=bracket-old,edge=edge-bracket,
               suffix_events=ne,suffix=s1-s0,group_events=ng,group=g1-g0,
               affected_before_q15=both0,affected_after_q15=both1,price=both1-both0,
               D=int(d),search_q15=int(r),search_cost=j/32768)
    stages=[]
    for work in [AREA,E,S,G]:
        _,base=verify(work/'wire'/name)
        with (base/'pictures.csv').open() as fp:
            stages.append({int(t['poc']):t for t in csv.DictReader(fp)})
    if {k[0] for k in records}!=set(range(point['frames'])):
        raise ValueError('unmatched picture coverage')
    results=[]
    for poc in stages[0]:
        ctus=[v for k,v in records.items() if k[0]==poc]
        row={k:sum(c[k] for c in ctus) for k in ctus[0]}
        r85,r86,r87,r89=(int(stage[poc]['frac_q15']) for stage in stages)
        if (r85,r86-r85,r87,r89)!=(row['bracket'],row['edge'],row['suffix'],row['group']):
            raise ValueError(f'normal writer or replay disagrees on POC {poc}')
        results.append(dict(poc=poc,ctus=len(ctus),**row,delta_J_per_lambda=row['price']/32768,
             file_bits=sum(int(x[poc]['total']) for x in stages[1:]),
             wins=sum(c['price']<0 for c in ctus),losses=sum(c['price']>0 for c in ctus)))
    if sum(r['file_bits'] for r in results)!=point['delta89']-point['delta82']:
        raise ValueError('file difference mismatch')
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'pictures.csv',results)
    summary={k:sum(r[k] for r in results) for k in results[0] if k!='poc'}
    publish_text(out/'identity.json',json.dumps(dict(summary=summary,proof=sigs,outputs=m['outputs'],
            note='R82 to R89. Search D and costs are the unchanged trajectory; only final emitted bin prices differ.'),
            indent=2)+'\n')
    print(summary,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    verify_point(a.name,a.out)
