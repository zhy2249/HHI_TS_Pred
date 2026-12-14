#!/usr/bin/env python3
"""Freeze an IP64 forecast before the second GOP. Separate R123 event coverage and price from the R122 contribution."""
import argparse
from collections import Counter,defaultdict
import io
import json
from pathlib import Path
import subprocess

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r107_phase import read,predict,compare,FAMILIES
from ts_r123_report import read_packets,R122,WORK,events,PRICE


def stage(name,length):
    sources,receipts,sig,pics,rd,kinds=read(name,length,True)
    before=sources[122]
    active=read_packets(WORK,123,name)
    original,_=verify(R122/'fixed/v122'/name)
    live,folder=verify(WORK/'fixed/v123'/name)
    if live['inputs']['source']!=original['inputs']['source'] or list(active)!=list(before):
        raise ValueError('different anchor')
    receipts['123']=sha(folder.parent/'ok.json')
    actual=defaultdict(Counter)
    for poc,g,k,j,q,y,seen,w,h in events(folder,'survival.gz'):
        if g not in (11,12,13) or poc not in (0,64):raise ValueError('unexpected cross-channel state')
        actual[poc].update(n=1,delta=PRICE[q][y]-PRICE[j][y])
    delta={}
    for poc,row in active.items():
        entry={k:row[k]-before[poc][k] for k in ('total','frac_q15','interval_q15','renorm','flush','escape','sps')}
        entry['base_bits']=row['base_bits']
        if (row['base_bits']!=before[poc]['base_bits'] or entry['frac_q15']!=actual[poc]['delta'] or
            (poc not in (0,64) and any(entry[k] for k in ('renorm','flush','escape','interval_q15','sps')))):
            raise ValueError('inter-picture leakage or unaccounted cost')
        for label in FAMILIES:
            entry[label+'_count']=actual[poc]['n'] if label=='cbf' else 0
            entry[label+'_q15']=actual[poc]['delta'] if label=='cbf' else 0
        delta[poc]=entry
    return {122:before,123:delta},receipts,sig,pics,rd,kinds


def run(name,out,prior):
    new=name.replace('_n33_','_n65_')
    if name==new or not name.startswith('RA_'):raise ValueError('33-frame RA source')
    if not prior and (AREA/'points'/new).exists():raise ValueError('target already started')
    source,controls,sig,pics,rd,kinds=stage(name,33)
    witness=io.StringIO()
    rows=predict(source,witness)
    forecast=[]
    for item in rows:
        if item['version']!=123:continue
        base=next(x for x in rows if x['version']==122 and x['assumption']==item['assumption'])
        if base['anchor_bits']!=item['anchor_bits']:raise ValueError('wrong denominator')
        forecast.append(dict(assumption=item['assumption'],anchor_bits=base['anchor_bits'],
             r122_bits=base['forecast_delta_bits'],r123_increment_bits=item['forecast_delta_bits'],
             r123_bits=base['forecast_delta_bits']+item['forecast_delta_bits'],
             r123_pct=base['forecast_pct']+item['forecast_pct']))
    meta=dict(source=name,target=new,receipts=controls,algorithm=sha(Path(__file__)),
        phase=sha(ROOT/'scripts/ts_r107_phase.py'),proof=sha(ROOT/'lean/TSPred/PhaseForecast.lean'),
        checker=sha(ROOT/'lean/CheckPhaseForecast.lean'),scope='Current denominator, stage 122 full, stage 123 incremental over R122. RA 65 single point, not BD-Rate.')
    if prior:
        sealed=load(prior/'identity.json')
        if (any(sealed[k]!=v for k,v in meta.items()) or sha(prior/'forecast.csv')!=sealed['forecast'] or
            sha(prior/'exact.txt')!=sealed['witness']):raise ValueError('forecast not sealed')
        dst,targets,recipe,reconstructed,observed,types=stage(new,65)
        if sig!=recipe or list(observed)[:33]!=list(rd) or any(kinds[p][0]!=types[p][0] for p in rd):
            raise ValueError('different recipe or reference layout')
        actual,detail=compare(source,dst,witness)
        filtered=[x for x in detail if x['version']==123 and x['family']=='cbf']
        for r in forecast:
            role=r['assumption']
            a,b=(next(t for t in actual if t['version']==v and t['assumption']==role) for v in (122,123))
            r123=a['actual_pct']+b['actual_pct']
            a['r123_pct']=b['r123_pct']=r123
            a['r123_error_pp']=b['r123_error_pp']=r123-r['r123_pct']
        meta.update(verification=targets,prior=sha(prior/'identity.json'),matched_md5=sum(reconstructed[p]==pics[p] for p in rd),
          matched_quality=sum(observed[p][1:]==rd[p][1:] for p in rd),matched_rate=sum(observed[p][0]==rd[p][0] for p in rd))
    out.mkdir(parents=True,exist_ok=True)
    proof=out/'exact.txt'
    publish_text(proof,witness.getvalue())
    status=subprocess.check_output(['lake','env','lean','--run','CheckPhaseForecast.lean',str(proof.resolve())],
                                  cwd=ROOT/'lean',text=True).strip()
    if status!=f'forecasts=6 splits={80 if prior else 0} verified={4 if prior else 0}':raise ValueError(status)
    write_csv(out/'forecast.csv',forecast)
    meta.update(checked=status,forecast=sha(out/'forecast.csv'),witness=sha(proof))
    if prior:
        if meta['forecast']!=sealed['forecast']:raise ValueError('changed forecast')
        write_csv(out/'error.csv',actual)
        write_csv(out/'support.csv',filtered)
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status,[(r['assumption'],r['r123_pct']) for r in forecast])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--prior',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.name,a.out.resolve(),a.prior)
