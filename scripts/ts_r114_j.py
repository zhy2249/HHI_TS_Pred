#!/usr/bin/env python3
"""Validate the adaptive skip writer with a paired R109 search and the independent fixed-header mirror."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import verify,load
from ts_r96_report import audit,rank_contrast,budget_contrast
from ts_r102_j import logs

WORK=ROOT/'runs/ts_r114'


def fields(path,tag):
    flags={}
    for line in (path/'encode.stderr').read_text().splitlines():
        t=line.split()
        if not t or t[0]!=tag:continue
        idx=tuple(map(int,t[1:3]))
        if idx in flags:raise ValueError('duplicate '+tag)
        flags[idx]=list(map(int,t[3:]))
    return flags


def run(name,out):
    old,control=verify(ROOT/'runs/ts_r109/points'/name/'candidate')
    new,candidate=verify(WORK/'points'/name/'candidate')
    binary=load(WORK/'observed_writer/identity.json')
    if not binary['audit'] or new['signature']['programs']!=binary['programs']:
        raise ValueError('wrong writer')
    raw=logs(control);test=logs(candidate)
    if (not raw['R85_SEARCH'] or raw['R85_SEARCH']!=test['R85_SEARCH'] or
        raw['R102_FINAL']!=test['R102_FINAL'] or fields(control,'R109_FINAL')!=fields(candidate,'R109_FINAL')):
        raise ValueError('different search, post-hit or rank terms')
    pair=fields(candidate,'R114_FINAL')
    keys=set(raw['R85_SEARCH'])
    if set(pair)!=keys or set(fields(control,'R109_FINAL'))!=keys or any(set(f)!=keys for t in (raw,test) for f in t.values()):
        raise ValueError('different CTU coverage')
    timed={};receipts={};packets={}
    for v in (82,92,100,102,109,114):
        m,_,proof=audit(name,v,WORK/'fixed',WORK/'native/DecoderApp')
        timed[v]=m;receipts[v]=proof
        _,p=verify(WORK/'fixed'/f'v{v}'/name)
        with (p/'pictures.csv').open() as fp:
            packets[v]={int(r['poc']):{k:int(x) for k,x in r.items()} for r in csv.DictReader(fp)}
    rank_contrast(name,timed,receipts)
    budget_contrast(name,timed,receipts)
    if any('normal_encoder' not in receipts[v] for v in (109,114)):
        raise ValueError('require both normal encoders')
    _,folder=verify(WORK/'wire/budget'/name)
    with (folder/'pictures.csv').open() as fp:
        oracle={int(r['poc']):r for r in csv.DictReader(fp)}
    detail=[]
    if {i for i,_ in keys}!=set(packets[114]):raise ValueError('incomplete picture set')
    for poc,now in packets[114].items():
        prev=packets[109][poc]
        row=Counter()
        ids=sorted(i for p,i in keys if p==poc)
        if not ids or ids!=list(range(len(ids))):raise ValueError('wrong CTU addresses')
        for addr in ids:
            key=poc,addr
            if len(pair[key])!=14:raise ValueError('charge width')
            D,R,_,J=raw['R85_SEARCH'][key]
            row.update(search_D=int(D),search_rate_q15=int(R),search_J_per_lambda=float(J)/32768)
            change=events=0
            for i,label in enumerate(('down','up')):
                n,a,b,changed,without,c0,c1=pair[key][7*i:7*i+7]
                if a!=c0 or b!=c1 or not 0<=changed<=n:raise ValueError('normalization')
                row[label+'_eligible']+=n
                row[label+'_changed']+=changed
                row[label+'_prior_q15']+=a
                row[label+'_bypass_q15']+=without-a
                row[label+'_delta_q15']+=b-a
                events+=changed
                change+=b-a
            for table in ('R85_FINAL','R89_FINAL','R92_FINAL'):
                before=list(map(int,raw[table][key]))
                after=list(map(int,test[table][key]))
                if (after[-1]-before[-1]!=change or after[-2]!=before[-2] or
                    (table!='R85_FINAL' and before[:-2]!=after[:-2])):
                    raise ValueError('extra cost drift in '+table)
            row.update(ctus=1,affected=int(events>0),wins=int(change<0),losses=int(change>0),
                       ties=int(change==0),delta_q15=change,delta_J_per_lambda=change/32768)
        if row['delta_q15']!=now['frac_q15']-prev['frac_q15']:
            raise ValueError('explicit CTU sum differs from replay')
        if (now['total']-prev['total']!=int(oracle[poc]['total'])+now['sps']-prev['sps']):
            raise ValueError('wrong actual packet')
        detail.append(dict(poc=poc,**row,vs_r109=now['total']-prev['total'],vs_current=now['total']))
    total={k:sum(row[k] for row in detail) for k in detail[0] if k!='poc'}
    if total['vs_r109']!=8*(new['file_bytes']-old['file_bytes']):raise ValueError('file mismatch')
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'pictures.csv',detail)
    publish_text(out/'identity.json',json.dumps(dict(name=name,receipts=receipts,summary=total,search_equal=True,
        writer=sha(WORK/'observed_writer/identity.json'),scope='R114 minus R109 on selected CTUs, no timing from instrumentation'),
        indent=2)+'\n')
    print(total)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.name,a.out)
