#!/usr/bin/env python3
"""Freeze and then validate the IP64 forecast on an independently selected C-class interval."""
import argparse
from collections import Counter,defaultdict
import io
import json
from pathlib import Path
import re
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_verify import paired
from ts_r107_phase import predict,compare,FAMILIES
from ts_r122_report import read_packets
from ts_r136_observe import WORK

SHORT='RA_PartyScene_s96_n33_q37'
TRANSFER='RA_PartyScene_s320_n65_q37'


def evidence(name):
    ref,path,_,pics,rd=paired(name,'reference')
    s=ref['signature'];n=s['frames']
    if (s['configuration']!='RA' or s['sequence']!='PartyScene' or s['qp']!=37 or
        (s['start'],n) not in ((96,33),(320,65)) or '--IntraPeriod=64' not in s['flags']):
        raise ValueError('unregistered reference')
    kind={int(p):(int(t),label) for p,t,label in re.findall(
        r'^POC\s+(\d+).*?TId:\s*(\d+)\s*\(\s*(\w+),',(path/'encode.log').read_text(),re.M)}
    if (list(kind)!=list(rd) or not kind[0][1].startswith('IDR') or kind[32]!=(0,'TRAIL') or
        (n==65 and kind[64]!=(0,'CRA'))):raise ValueError('intra period pattern')
    options=list(s['flags']);options[options.index('-f')+1]='N'
    options=['--FrameSkip=S' if arg.startswith('--FrameSkip=') else arg for arg in options]
    recipe={k:s[k] for k in ('inputs','programs','sequence','configuration','revision','qp')}
    recipe['flags']=options
    tables={};receipts=dict(reference=sha(path.parent/'ok.json'))
    for v in (131,136):
        m,folder=verify(WORK/f'fixed/v{v}'/name)
        if (m['inputs']['reference_receipt']!=receipts['reference'] or m['inputs']['source']!=ref['outputs']['stream.bin']
            or m['inputs']['version']!=v or check_log(folder/'decode.log',n,True,True)[0]!=pics):
            raise ValueError('unpaired production stream')
        receipts[str(v)]=sha(folder.parent/'ok.json')
        table=read_packets(WORK,v,name)
        if list(table)!=list(rd) or sum(r['total'] for r in table.values())!=m['delta']:
            raise ValueError('unexpected pictures')
        info=defaultdict(Counter)
        for line in (folder/'account.log').read_text().splitlines():
            if not line.startswith('R78_P '):continue
            i,arm,g,count,_,fee,*_=map(int,line.split()[1:])
            if arm not in (0,28) or not 0<=g<len(FAMILIES):raise ValueError('family')
            info[i,g][arm]+=count;info[i,g]['price']+=fee if arm else -fee
        for i,(poc,r) in enumerate(table.items()):
            if r['index']!=i or r['base_bits']!=int(rd[poc][0]):raise ValueError('cost')
            for g,label in enumerate(FAMILIES):
                x=info[i,g]
                if x[0]!=x[28]:raise ValueError('different symbol coverage')
                r[label+'_count']=x[0];r[label+'_q15']=x['price']
            if sum(r[f+'_q15'] for f in FAMILIES)!=r['frac_q15']:raise ValueError('unaccounted fees')
        tables[v]=table
    return tables,receipts,recipe


def run(out,prior):
    if not prior and (AREA/'points'/TRANSFER).exists():raise ValueError('new interval already started')
    tables,receipts,recipe=evidence(SHORT)
    proof=io.StringIO()
    predicted=predict(tables,proof)
    signed=dict(source=SHORT,target=TRANSFER,receipts=receipts,recipe=recipe,
        scope='A different time range and duration. Prefix and second group errors include content change. No anchor or BD-Rate imputation.')
    out.mkdir(exist_ok=True,parents=True)
    if prior:
        old=load(prior/'identity.json')
        if any(old[k]!=v for k,v in signed.items()):raise ValueError('changed controls')
        actual,receipts2,another=evidence(TRANSFER)
        if recipe!=another:raise ValueError('different source project or data')
        summary,parts=compare(tables,actual,proof)
        write_csv(out/'error.csv',summary);write_csv(out/'families.csv',parts)
        signed.update(prior=sha(prior/'identity.json'),target_receipts=receipts2)
    checkpoint=out/'exact.txt'
    publish_text(checkpoint,proof.getvalue())
    check=subprocess.check_output(['lake','env','lean','--run','CheckPhaseForecast.lean',str(checkpoint.resolve())],
                                   cwd=ROOT/'lean',text=True).strip()
    if check!=f'forecasts=6 splits={80 if prior else 0} verified={4 if prior else 0}':raise ValueError(check)
    write_csv(out/'forecast.csv',predicted)
    digest=sha(out/'forecast.csv')
    if prior and old['prediction']!=digest:raise ValueError('prior numbers changed')
    signed.update(lean=check,proof=sha(checkpoint),prediction=digest)
    publish_text(out/'identity.json',json.dumps(signed,indent=2)+'\n')
    print(check,[(r['version'],r['assumption'],r['forecast_pct']) for r in predicted])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--validate',type=Path)
    a=p.parse_args()
    run(a.out.resolve(),a.validate)
