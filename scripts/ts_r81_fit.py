#!/usr/bin/env python3
"""Freeze and evaluate two-history residual support against exactly the same R69 skip probabilities."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess

import numpy as np
from ts_grid_fit import native_table,TRAIN
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import D,INDEX
from ts_r80_fit import LEAVES,leaf_costs


def histogram(w,name,signature):
    d=w/name;m=json.loads((d/'ok.json').read_text())
    if sha(d/'ok.json')!=signature or any(sha(d/k)!=v for k,v in m['files'].items()):
        raise ValueError('R81 observation changed')
    counts=Counter()
    for r in csv.DictReader((d/'hist.csv').open()):
        direction,drift=int(r['direction']),int(r['drift'])
        if direction:
            if int(r['valid'])!=1 or not drift:raise ValueError('neutral drift cannot imply nonneutral direction')
            counts[int(drift>0),int(direction>0),int(r['base_row']),int(r['bin'])]+=int(r['count'])
    return counts,m


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('freeze','evaluate'))
    p.add_argument('--report',type=Path,required=True);p.add_argument('--work',required=True,type=Path)
    p.add_argument('--frozen',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);w=a.work.resolve();price=native_table()
    ids=json.loads((a.report/'identity.json').read_text());cases={k['name']:histogram(w,k['name'],k['receipt']) for k in ids['observations']}
    if a.action=='freeze':
        if set(cases)!=set(TRAIN):raise ValueError('upstream four development sources are fixed')
        merged=Counter()
        for h,_ in cases.values():merged.update(h)
        winners=[];cert=[(0,j,int(v[0]),int(v[1])) for j,v in enumerate(price)]
        cert.extend((1,*k,c) for k,c in sorted(merged.items()))
        for k,s in LEAVES:
            costs=leaf_costs(merged,price,k,s);index=int(np.argmin(costs))
            record=(k,s,int(D[index]),int(costs[index]));cert.append((2,*record));winners.append(record)
        path=w/'transition_class_fit.txt';publish(path,''.join(' '.join(map(str,r))+'\n' for r in cert))
        proof=subprocess.check_output(['lake','env','lean','--run','CheckTemporalRankFit.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
        definition=dict(method='affine pooled Bayesian next-occupancy drift times association, zero gives original R69; conditioned estimates only in the nonneutral subset',
            fitted=['pooled','raw drift sign','posterior direction sign'],training=list(TRAIN),source=sha(a.report/'identity.json'),
            collector=ids['collector'],order='0, -1, 1, ..., -64, 64',winners=winners,proof=proof,certificate=sha(path))
        a.frozen.parent.mkdir(parents=True,exist_ok=True);publish(a.frozen,json.dumps(definition,indent=2)+'\n')
    fit=json.loads(a.frozen.read_text())
    if fit['collector']!=ids['collector'] or a.action=='evaluate' and set(cases)&set(fit['training']):
        raise ValueError('overlap with development data or incompatible R69 receiver')
    idx={(k,s):list(D).index(d) for k,s,d,score in fit['winners']}
    def at(k,s,j,b):return int(price[INDEX[idx[k,s],j],b])
    rows=[]
    for name,(hist,m) in cases.items():
        orig=pooled=drift=direction=alternate=limit=0
        for (u,v,j,b),n in hist.items():
            orig+=n*int(price[j,b]);pooled+=n*at(0,0,j,b);drift+=n*at(1,u,j,b);direction+=n*at(2,v,j,b)
            alternate+=n*at(2,u,j,b)
            if u!=v:limit+=n*abs(at(2,1,j,b)-at(2,0,j,b))
        if abs(direction-alternate)>limit:raise ValueError('same-table finite-price difference bound failed')
        nbits=m['native_picture_bits'];rows.append(dict(name=name,anchor_bits=nbits,all_R69_gates=m['metrics']['gates'],
            two_real_references=m['metrics']['two_references'],active=sum(hist.values()),native_R69_frac=orig,
            pooled_delta_bits=(pooled-orig)/32768,drift_delta_bits=(drift-orig)/32768,direction_delta_bits=(direction-orig)/32768,
            direction_over_pooled_bits=(direction-pooled)/32768,direction_over_drift_bits=(direction-drift)/32768,
            direction_delta_pct=100*(direction-orig)/32768/nbits,sign_association_delta_same_table_bits=(direction-alternate)/32768,
            sign_association_bound_bits=limit/32768))
    write_csv(a.out/'points.csv',rows)
    publish(a.out/'identity.json',json.dumps(dict(frozen=sha(a.frozen),observations=sha(a.report/'identity.json'),
         scope='same R69 skip events and causal native row, fixed D, native fractional price; transport not included'),indent=2)+'\n')


if __name__=='__main__':
    main()
