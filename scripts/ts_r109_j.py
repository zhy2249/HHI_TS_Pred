#!/usr/bin/env python3
"""Verify actual writer J at each R109 CTU. The frozen R102 search is the decision control."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import verify,load
from ts_r96_report import audit,rank_contrast
from ts_r102_j import logs

WORK=ROOT/'runs/ts_r109'


def run(name,out):
    ref,previous=verify(ROOT/'runs/ts_r102/points'/name/'candidate')
    writer,current=verify(WORK/'points'/name/'candidate')
    program=load(WORK/'observed_writer/identity.json')
    if not program['audit'] or program['programs']!=writer['signature']['programs']:
        raise ValueError('expected instrumented R109 writer')
    a=logs(previous);b=logs(current)
    keys=b['R85_SEARCH']
    if not keys or any(a[k]!=b[k] for k in ('R85_SEARCH','R85_FINAL','R89_FINAL','R92_FINAL')):
        raise ValueError('different search metrics or earlier branch')
    rank={}
    for line in (current/'encode.stderr').read_text().splitlines():
        t=line.split()
        if t and t[0]=='R109_FINAL':
            pair=tuple(map(int,t[1:3]))
            if len(t)!=15 or pair in rank:raise ValueError('repeated CTU')
            rank[pair]=list(map(int,t[3:]))
    if set(rank)!=set(keys) or any(set(table)!=set(keys) for v in [a,b] for table in v.values()):
        raise ValueError('missing CTU coverage')
    observed={};receipts={};packets={}
    for version in (82,92,100,102,109):
        source=WORK/'fixed'
        signed,_,proof=audit(name,version,source,WORK/'native/DecoderApp')
        observed[version]=signed
        receipts[version]=proof
        _,folder=verify(source/f'v{version}'/name)
        with (folder/'pictures.csv').open() as fp:
            packets[version]={int(r['poc']):{k:int(v) for k,v in r.items()} for r in csv.DictReader(fp)}
    rank_contrast(name,observed,receipts)
    if 'normal_encoder' not in receipts[109] or 'normal_encoder' not in receipts[102]:
        raise ValueError('original normal encodes missing')
    if {k[0] for k in keys}!=set(packets[109]):raise ValueError('missing picture')
    details=[]
    for poc in packets[109]:
        ids=[addr for picture,addr in keys if picture==poc]
        if not ids or ids!=list(range(len(ids))):raise ValueError('CTU order')
        group=Counter()
        for addr in ids:
            idx=poc,addr
            D,R,one,J=keys[idx]
            if not math.isclose(int(D)*float(one)+int(R),float(J),rel_tol=1e-12):
                raise ValueError('J scale')
            x=list(map(int,a['R102_FINAL'][idx]))
            y=list(map(int,b['R102_FINAL'][idx]))
            if (x[:3]!=y[:3] or x[5]!=y[5] or y[2]!=y[3] or y[4]!=y[5] or
                x[1:4]!=x[6:9] or y[1:4]!=y[6:9]):raise ValueError('R100 full correction differs')
            group.update(ctus=1,search_D=int(D),search_q15=int(R),search_J_per_lambda=float(J)/32768,
                         post_full_q15=y[2]-y[1],post_mid_q15=x[3]-x[1])
            total=affected=0
            for i,tag in enumerate(('low','high')):
                n,old,new,changed,c0,c1=rank[idx][6*i:6*i+6]
                if not (old==c0 and new==c1 and 0<=changed<=n):
                    raise ValueError('GT1 normalized price mismatch')
                total+=new-old
                affected+=changed
                group[tag+'_events']+=n
                group[tag+'_changed']+=changed
                group[tag+'_q15']+=new-old
                group[tag+'_base_q15']+=old
            group.update(acted=int(affected>0),wins=int(total<0),losses=int(total>0),ties=int(total==0),
                         delta_q15=total,delta_J_per_lambda=total/32768)
        p={v:packets[v][poc] for v in packets}
        if (group['delta_q15']!=p[109]['frac_q15']-p[100]['frac_q15'] or
            group['post_full_q15']!=p[100]['frac_q15']-p[92]['frac_q15'] or
            group['post_mid_q15']!=p[102]['frac_q15']-p[92]['frac_q15']):
            raise ValueError('per-picture price delta')
        details.append(dict(poc=poc,**group,vs_current=p[109]['total'],vs_r100=p[109]['total']-p[100]['total'],
                     vs_r102=p[109]['total']-p[102]['total']))
    total={k:sum(row[k] for row in details) for k in details[0] if k!='poc'}
    if total['vs_r102']!=8*(writer['file_bytes']-ref['file_bytes']):raise ValueError('normal packet totals')
    with (ROOT/'docs/experiments/results/r109_contrast/first/points.csv').open() as fp:
        prior=next(r for r in csv.DictReader(fp) if r['name']==name)
    for tag in ('low','high'):
        if (total[tag+'_q15']!=int(prior[tag+'_delta_q15']) or
            total[tag+'_changed']!=int(prior[tag+'_changed'])):raise ValueError('independent ablation mismatch')
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'pictures.csv',details)
    publish_text(out/'identity.json',json.dumps(dict(name=name,summary=total,
            search_metrics_equal=True,receipts=receipts,writer=sha(WORK/'observed_writer/identity.json'),
            baseline=prior['both_receipt'],scope='ordinary search with instrumented final writer, costs relative to R100; timing excluded'),
            indent=2)+'\n')
    print(total)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.name,a.out)
