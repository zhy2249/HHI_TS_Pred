#!/usr/bin/env python3
"""Cross-check the R92 writer's paired price at each CTU and the actual file independently."""
import argparse
import csv
import json
import math
from pathlib import Path
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT, sha
from ts_r85_point import verify
from ts_r85_probe import AREA
from ts_r86_probe import WORK as E
from ts_r87_probe import WORK as S
from ts_r89_probe import WORK as G
from ts_r92_gate import WORK
from ts_r92_validate import summarize


def audit(name,source,out):
    with tempfile.TemporaryDirectory(dir=WORK) as td:
        with (Path(td)/'charges').open('x') as fp:
            point,signed=summarize(name,fp)
    if point['writer']!='normal+repack':
        raise ValueError('requires final writer')
    meta,folder=verify(WORK/'points'/name/'candidate')
    tables={tag:{} for tag in ('R85_SEARCH','R85_FINAL','R89_FINAL','R92_FINAL')}
    for line in (folder/'encode.stderr').read_text().splitlines():
        t=line.split()
        if not t or t[0] not in tables:
            continue
        table=tables[t[0]]
        key=tuple(map(int,t[1:3]))
        if key in table:raise ValueError('repeated CTU')
        table[key]=t[3:]
    search,skip,suffix,gate=tables.values()
    if (not search or {k[0] for k in search}!=set(range(point['frames'])) or
        any(set(v)!=set(search) for v in tables.values())):
        raise ValueError('unequal search and final CTU coverage')
    data={}
    for k,vals in search.items():
        d,r,scale,j=map(float,vals)
        if not math.isclose(d*scale+r,j,rel_tol=1e-12):
            raise ValueError('wrong search cost')
        n,changed,b0,b1,x,y=map(int,skip[k])
        bracket,ne,s0,s1,ng,g0,g1,old,prev=map(int,suffix[k])
        if x!=b0 or y!=b1 or old!=b0+s0+g0 or prev!=b1+s1+g1:
            raise ValueError('R89 RdCost disagrees')
        raw=list(map(int,gate[k]))
        if len(raw)!=14:raise ValueError('unexpected R92 cost data')
        original,actual=raw[-2:]
        if old+sum(raw[1:12:4])!=original or prev+sum(raw[2:12:4])!=actual:
            raise ValueError('R92 RdCost disagrees')
        data[k]=dict(search_D=int(d),search_q15=int(r),search_J_per_lambda=j/32768,
                     bracket=bracket-b0,edge=b1-bracket,suffix=s1-s0,group=g1-g0,
                     root=raw[2]-raw[1],luma=raw[6]-raw[5],chroma=raw[10]-raw[9],
                     changed=sum(raw[3:12:4]),old_q15=original,new_q15=actual,delta_q15=actual-original)
    rows=[];layers=[]
    for directory in (AREA,E,S,G,WORK):
        _,wire=verify(directory/'wire'/name)
        with (wire/'pictures.csv').open() as fp:
            layers.append({int(row['poc']):row for row in csv.DictReader(fp)})
    for poc in layers[0]:
        group=[x for (p,_),x in data.items() if p==poc]
        row={key:sum(c[key] for c in group) for key in group[0]}
        values=[layer[poc] for layer in layers]
        da,db,dc,dd=[int(t['frac_q15']) for t in values[:4]]
        if (da,db-da,dc,dd)!=(row['bracket'],row['edge'],row['suffix'],row['group']):
            raise ValueError('wrong base price')
        if sum(row[f] for f in ('bracket','edge','suffix','group','root','luma','chroma'))!=row['delta_q15']:
            raise ValueError('incomplete decomposition')
        rows.append(dict(poc=poc,ctus=len(group),**row,
                         wins=sum(x['delta_q15']<0 for x in group),losses=sum(x['delta_q15']>0 for x in group),
                         delta_J_per_lambda=row['delta_q15']/32768,
                         file_bits=sum(int(t['total']) for t in values[1:]),
                         increment_bits=int(values[-1]['total'])))
    total={k:sum(r[k] for r in rows) for k in rows[0] if k!='poc'}
    with (source/'components.csv').open() as fp:
        independently={r['family']:r for r in csv.DictReader(fp) if r['name']==name}
    if (set(independently)!={'root','luma','chroma'} or
            any(int(r['adaptive'])!=total[k] for k,r in independently.items()) or
            sum(int(v['changed']) for v in independently.values())!=total['changed']):
        raise ValueError('CBF replay disagrees')
    if (total['increment_bits']!=point['increment_bits'] or
        total['file_bits']!=8*(point['bytes']-verify(AREA/'points'/name/'r82')[0]['file_bytes'])):
        raise ValueError('nominal payload disagrees')
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'pictures.csv',rows)
    publish_text(out/'identity.json',json.dumps(dict(summary=total,proof=signed,writer=meta['outputs'],
                 replay=sha(source/'components.csv'),unit='q15 price differences on the fixed trajectory; file bits include flush and SPS'),
                 indent=2)+'\n')
    print(total,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name')
    parser.add_argument('--source',type=Path,default=ROOT/'docs/experiments/results/r92_causal/paid')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    audit(args.name,args.source,args.out)
