#!/usr/bin/env python3
"""Run a bounded independent fixed-history validation using signed native price, inverse, and subset receipts."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha


def combine(name,selected,filters,out):
    expected=list(csv.DictReader((selected/'points.csv').open()));rows=[];identities=[]
    for strategy in ('encoder_only','joint'):
        measured=list(csv.DictReader((filters[strategy]/'points.csv').open()))
        identities.append(dict(strategy=strategy,filtered=sha(filters[strategy]/'identity.json')))
        for r in measured:
            if r['name']!=name:continue
            x=next(v for v in expected if v['name']==name and v['first_poc']==r['first_poc'] and v['strategy']==strategy)
            if int(r['tus'])!=int(x['choose_H']) or r['source_bits']!=x['anchor_bits']:raise ValueError('wrong actual filtered subset')
            b=int(x['anchor_bits']);v=float(x['R_bits']);d=float(r['equivalent_D_bits'])
            rows.append(dict(name=name,first_poc=x['first_poc'],strategy=strategy,tus=int(x['tus']),choose_H=int(r['tus']),
                anchor_bits=b,residual_R_bits=v,prefilter_D_bits=x['prefilter_D_equivalent_bits'],filtered_D_bits=d,
                delta_SSE_Y=r['delta_SSE_Y'],delta_SSE_U=r['delta_SSE_U'],delta_SSE_V=r['delta_SSE_V'],
                filtered_J_pct=100*(v+d)/b,plus_24_signal_bits_pct=100*(v+d+(24 if int(x['first_poc'])==0 and strategy=='joint' and int(x['new_syntax_tus']) else 0))/b))
    out.mkdir(parents=True,exist_ok=True);write_csv(out/'points.csv',rows)
    publish(out/'identity.json',json.dumps(dict(selection=sha(selected/'subsets.json'),models=sha(selected/'identity.json'),filters=identities),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('name')
    p.add_argument('--shadow',type=Path,default=ROOT/'runs/ts_r53/shadow')
    p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r54/validation');p.add_argument('--out',type=Path,default=ROOT/'docs/experiments/results/r54_local/validation')
    p.add_argument('--frozen',type=Path,default=ROOT/'docs/experiments/results/r54_local/train/frozen.json')
    a=p.parse_args();n=a.name;w=(a.work/n).resolve();out=(a.out/n).resolve();sh=a.shadow.resolve()
    local=ROOT/'runs/ts_r54';ive=local/'inverse/DecoderApp';price=local/'price/DecoderApp'
    def run(tool,*args):subprocess.run([sys.executable,str(ROOT/'scripts'/tool),*map(str,args)],cwd=ROOT,check=True)
    run('ts_r52_replay.py',n,'--shadow',sh,'--choices','--program',ive,'--work',w/'inverse','--out',out/'inverse')
    run('ts_r52_price.py',n,'--shadow',sh,'--choices','--program',price,'--work',w/'price','--out',out/'price','--distortion',out/'inverse')
    run('ts_r54_actual.py','gather',n,'--shadow',sh,'--work',local/'vectors','--inverse',w/'inverse','--price',w/'price',
        '--distortion',out/'inverse','--proof',out/'price')
    run('ts_r54_actual.py','select',n,'--shadow',sh,'--work',local/'vectors','--out',w/'selection','--frozen',a.frozen.resolve())
    filters={}
    for s in ('encoder_only','joint'):
        filters[s]=out/('filtered_'+s)
        run('ts_r52_replay.py',n,'--shadow',sh,'--program',local/'joint_filters/DecoderApp','--work',w/('filtered_'+s),
            '--selection',w/'selection','--strategy',s,'--out',filters[s])
    combine(n,w/'selection',filters,out/'comparison')


if __name__=='__main__':main()
