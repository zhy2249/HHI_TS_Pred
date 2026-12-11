#!/usr/bin/env python3
"""Separate ideal mixture redundancy, Q24 recursion error, real price-table effects and actual wire output."""
import argparse
import csv
import json
import math
import os
import re
import subprocess
from collections import defaultdict
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_wire_replay import build_probe,run_case

B=32768


def ideal(score):
    s=score/B
    return 1-max(0.,s)-math.log1p(2**(-abs(s)))/math.log(2.)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--frozen',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--prior',type=Path,default=ROOT/'docs/experiments/results/r63_mixture/wire');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    meta=json.loads((a.frozen/'frozen.json').read_text());file=a.frozen/'table.txt'
    if sha(file)!=meta['table']:raise ValueError('wrong fee table')
    os.environ['HHI_R62_TABLE']=str(file.resolve())
    if not (w/'DecoderApp').exists():build_probe(a.build.resolve(),w,ordinary='log_gate')
    mantissa=(ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h').read_text().split('mantissa={',1)[1].split('};',1)[0]
    table=w/'mantissa.txt';publish(table,'\n'.join(re.findall(r'[0-9]+',mantissa))+'\n')
    prior=list(csv.DictReader((a.prior/'pictures.csv').open()));known={v['name']:v for v in json.loads((a.prior/'identity.json').read_text())}
    rows=[];points=[];pictures=[];identity=[]
    for n in a.names:
        rows+=run_case(w,out,folder(n),None,policies=(0,4,8,12),profile='log_gate');trace=w/n/'trace.log';samples=[];resets=[];detail=[]
        if known[n]['stream']!=rows[-4]['stream_sha'] or known[n]['table']!=sha(file):raise ValueError('different causal predecessor')
        for ln in trace.read_text().splitlines():
            if ln.startswith('R65_V '):samples.append(ln[6:])
            if ln.startswith('R65_RESET '):resets.append(int(ln.split()[1]))
            if ln.startswith('R65_P '):
                poc,f,k,num,raw,fixed,old,new,s,clamp=map(int,ln.split()[1:])
                detail.append(dict(name=n,poc=poc,family=f,band=k,bins=num,native=raw,fixed=fixed,q24=old,log_evidence=new,last_score=s,q24_at_limit=clamp))
        lookup={(int(v['poc']),int(v['family']),int(v['band'])):v for v in prior if v['name']==n}
        if len(lookup)!=len(detail) or not resets or resets[0]!=0:raise ValueError('unmatched causal epoch or count')
        groups=defaultdict(list)
        for r in detail:
            i,f,k=r['poc'],r['family'],r['band'];old=lookup[i,f,k]
            if (r['bins'],r['native'],r['fixed'],r['q24'])!=tuple(int(old[x]) for x in ('bins','native','fixed','local')):
                raise ValueError('the fixed models or the earlier recursive posterior changed')
            epoch=max(t for t in resets if t<=i);g=groups[epoch,f,k];previous=g[-1]['last_score'] if g else 0
            if r['last_score']!=previous+r['native']-r['fixed']:raise ValueError('lost log evidence or overflow')
            g.append(r)
        pictures.extend(detail)
        den=int(rows[-4]['anchor_picture_bits'])
        for scope in ('all','CBF','skip'):
            selected=[g for (_,f,_),g in groups.items() if scope=='all' or (scope=='skip')==(f==0)]
            vals={key:sum(v[key] for g in selected for v in g) for key in ('bins','native','fixed','q24','log_evidence','q24_at_limit')}
            relative={key:(vals[key]-vals['native'])/B for key in ('fixed','q24','log_evidence')}
            perfect=sum(ideal(g[-1]['last_score']) for g in selected)
            oracle=-sum(max(0,g[-1]['last_score'])/B for g in selected)
            if not -1e-7<=perfect-oracle<=len(selected)+1e-7:raise ValueError('ideal group regret failed')
            points.append(dict(name=n,scope=scope,anchor_bits=den,groups=len(selected),eligible=vals['bins'],q24_at_limit=vals['q24_at_limit'],
                oracle_bits=oracle,ideal_bits=perfect,ideal_regret_bits=perfect-oracle,**{k+'_bits':v for k,v in relative.items()},
                q24_over_ideal_bits=relative['q24']-perfect,log_over_ideal_bits=relative['log_evidence']-perfect,
                J_pct=100*relative['log_evidence']/den))
        f=w/n/'log_witnesses.txt';publish(f,'\n'.join(samples)+'\n')
        checked=subprocess.check_output(['lake','env','lean','--run','CheckTemporalEvidence.lean',str(table),str(f)],cwd=ROOT/'lean',text=True).strip()
        identity.append(dict(name=n,stream=rows[-4]['stream_sha'],program=sha(w/'DecoderApp'),native=sha(trace),prior=known[n]['trace'],mantissa=sha(table),lean=checked))
    write_csv(out/'wire.csv',rows);write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',pictures)
    publish(out/'identity.json',json.dumps(identity,indent=2)+'\n')


if __name__=='__main__':main()
