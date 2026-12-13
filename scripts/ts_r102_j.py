#!/usr/bin/env python3
"""Verify two actual encoder traces at CTU granularity and reconcile their prices to independent arithmetic."""
from pathlib import Path
import argparse
import csv
import json
import math

from ts_durable_result import publish_text
from ts_r20_window import ROOT,sha
from ts_r20_results import write_csv
from ts_r85_point import verify,load
from ts_r96_report import audit

WORK=ROOT/'runs/ts_r102'


def logs(path):
    tables={s:{} for s in ('R85_SEARCH','R85_FINAL','R89_FINAL','R92_FINAL','R102_FINAL')}
    for line in (path/'encode.stderr').read_text().splitlines():
        t=line.split()
        if t and t[0] in tables:
            key=tuple(map(int,t[1:3]))
            table=tables[t[0]]
            if key in table:raise ValueError('duplicate record')
            table[key]=t[3:]
    return tables


def run(name,out):
    fixed=WORK/'fixed'
    decoder=WORK/'native/DecoderApp'
    meta,p=verify(WORK/'points'/name/'candidate')
    old,base=verify(ROOT/'runs/ts_r92/points'/name/'candidate')
    program=load(WORK/'observed_writer/identity.json')
    if not program['audit'] or program['programs']!=meta['signature']['programs']:
        raise ValueError('missing instrumented writer')
    prior=logs(base)
    current=logs(p)
    tables={}
    receipts={}
    for version in (92,100,102):
        _,_,receipts[version]=audit(name,version,fixed,decoder)
        _,folder=verify(fixed/f'v{version}'/name)
        with (folder/'pictures.csv').open() as fp:
            tables[version]={int(r['poc']):{k:int(v) for k,v in r.items()} for r in csv.DictReader(fp)}
    if any('normal_encoder' not in receipts[v] for v in (92,102)):
        raise ValueError('missing compatible normal encoding')
    keys=current['R85_SEARCH']
    if not keys or any(set(t)!=set(keys) for t in current.values()):
        raise ValueError('incomplete paired CTU coverage')
    if any(current[k]!=prior[k] for k in prior if k!='R102_FINAL'):
        raise ValueError('search, skip, suffix, group or CBF changed')
    if set(x for x,_ in keys)!=set(tables[102]):
        raise ValueError('picture coverage')
    with (verify(ROOT/'runs/ts_r101/checks'/name)[1]/'pictures.csv').open() as fp:
        oracle={int(row['poc']):row for row in csv.DictReader(fp)}
    rows=[]
    for poc in tables[102]:
        ids=[addr for frame,addr in keys if frame==poc]
        if ids!=list(range(len(ids))):raise ValueError('CTU address coverage')
        records=[]
        for addr in ids:
            dr,rate,scale,cost=keys[poc,addr]
            if not math.isclose(int(dr)*float(scale)+int(rate),float(cost),rel_tol=1e-12):
                raise ValueError('search RD normalization')
            n,x,y,z,mid,full,c0,c1,c2=map(int,current['R102_FINAL'][poc,addr])
            if (x,y,z)!=(c0,c1,c2) or not (0<=mid<=full<=n):
                raise ValueError('price or changed count')
            records.append(dict(search_D=int(dr),search_rate_q15=int(rate),search_J_per_lambda=float(cost)/32768,
                 eligible=n,changed100=full,changed102=mid,base=x,full=y,mid=z,
                 delta100=y-x,delta102=z-x,ctus=1,acted=int(mid>0),
                 wins100=int(y<x),losses100=int(y>x),wins102=int(z<x),losses102=int(z>x)))
        row={k:sum(c[k] for c in records) for k in records[0]}
        for version,label in [(100,'full'),(102,'mid')]:
            diff=row['delta'+str(version)]
            if (diff!=int(oracle[poc][label]) or
                diff!=tables[version][poc]['frac_q15']-tables[92][poc]['frac_q15']):
                raise ValueError('per-picture charge differs')
            row[f'J{version}_per_lambda_delta']=diff/32768
            row[f'file{version}_bits_delta']=tables[version][poc]['total']-tables[92][poc]['total']
        rows.append(dict(poc=poc,**row))
    summary={k:sum(row[k] for row in rows) for k in rows[0] if k!='poc'}
    if summary['file102_bits_delta']!=8*(meta['file_bytes']-old['file_bytes']):
        raise ValueError('physical byte count')
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'pictures.csv',rows)
    publish_text(out/'identity.json',json.dumps(dict(name=name,summary=summary,receipts=receipts,
        search_costs_equal=True,normal=[92,102],counterfactual=[100],writer=sha(WORK/'observed_writer/identity.json'),
        scope='same selected decisions and D; changes relative to R92; instrumented CPU excluded'),indent=2)+'\n')
    print(summary)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.name,a.out)
