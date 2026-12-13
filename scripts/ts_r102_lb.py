#!/usr/bin/env python3
"""Extend the signed 32-frame LB panel with an ordinary Current point and direct R82 arithmetic."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
from collections import defaultdict

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_fixed_workbook_analysis import CLASSES
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import verify,load,params
from ts_r85_probe import AREA
from ts_r85_ledger import quality
from ts_r89_bridge import curves
from ts_r96_fixed import replay,WORK as PREV

WORK=ROOT/'runs/ts_r102'
PAST=ROOT/'docs/experiments/results/r96_fixed/lb29'


def extend(name,receiver=102):
    original=AREA/'points'/name/'reference'
    ref,folder=verify(original)
    s=ref['signature']
    if s['configuration']!='LB' or s['frames']!=32 or s['role']!='reference':
        raise ValueError('only authorized LB reference windows')
    cwd,flags,inputs=params(s['sequence'],'LB',32,s['start'],s['qp'],Path.home()/'videos')
    if str(cwd)!=ref['cwd'] or flags!=s['flags'] or inputs!=s['inputs']:
        raise ValueError('new input recipe differs')
    build=ROOT/f'runs/ts_r{receiver}'
    out=build/'fixed'
    m,wire=replay(name,82,build/'native/DecoderApp',out,False)
    for previous in (102,109,114):
        other=ROOT/f'runs/ts_r{previous}/fixed/v82'/name
        if previous!=receiver and (other/'ok.json').exists():
            prior,_=verify(other)
            if prior['outputs']['stream.bin']!=m['outputs']['stream.bin']:
                raise ValueError('changed low-delay trajectory')
    normal=AREA/'points'/name/'r82'
    pics,rd=check_log(folder/'encode.log',32,False,False)
    if check_log(wire/'decode.log',32,True,True)[0]!=pics:raise ValueError('new receiver mismatch')
    if (normal/'ok.json').exists():
        p,orig=verify(normal)
        actual,values=check_log(orig/'encode.log',32,False,True)
        if (p['signature']['inputs']!=inputs or p['signature']['flags']!=flags or actual!=pics or
            any(values[i][1:]!=rd[i][1:] for i in rd) or
            p['outputs']['stream.bin']!=m['outputs']['stream.bin']):raise ValueError('normal R82 mismatch')
    fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',next(Path(p) for p in inputs
            if p.endswith('/'+s['sequence']+'.cfg')).read_text(),re.M)[1])
    bits=sum(int(row[0]) for row in rd.values())
    rate,col=quality(folder,32,rd)
    if bits!=ref['vcl_log_bits'] or abs(rate-bits*fps/32000)>0.000051:raise ValueError('anchor bitrate')
    with (wire/'pictures.csv').open() as fp:
        frames=list(csv.DictReader(fp))
    if (list(rd)!=[int(r['poc']) for r in frames] or sum(int(r['total']) for r in frames)!=m['delta']):
        raise ValueError('picture order or length')
    header=sum(int(r['sps']) for r in frames)
    return dict(name=name,sequence=s['sequence'],group=CLASSES[s['sequence']],start=s['start'],frames=32,
                qp=s['qp'],fps=fps,Current=bits*fps/32000,**col,R82=(bits+m['delta'])*fps/32000,
                R82pred=(bits+m['delta_q15']/32768+header)*fps/32000,
                reference=sha(original/'ok.json'),r82=m['outputs']['stream.bin'],checked=sha(wire.parent/'ok.json'),
                normal=sha(normal/'ok.json') if (normal/'ok.json').exists() else '')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--receiver',type=int,choices=(102,109,114,122),default=102)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    with (PAST/'points.csv').open() as fp:
        prev=list(csv.DictReader(fp))
    if len(prev)!=29:raise ValueError('incomplete prior records')
    rows=[]
    for r in prev:
        if r['group'] not in 'BCE':continue
        key=f"LB_{r['sequence']}_s{r['start']}_n32_q{r['qp']}"
        dest=PREV/'v82'/key
        signed,_=verify(dest)
        if sha(dest/'ok.json')!=r['checked'] or signed['outputs']['stream.bin']!=r['r82']:
            raise ValueError('old evidence changed')
        for k in ['start','frames','qp','fps']:r[k]=int(r[k])
        for k in ('Current','R82','R82pred','Y','U','V'):r[k]=float(r[k])
        rows.append(dict(**r,normal=''))
    for n in a.names:rows.append(extend(n,a.receiver))
    grouped=defaultdict(list)
    for row in rows:grouped[row['sequence'],row['start']].append(row['qp'])
    if any(len(values)!=len(set(values)) for values in grouped.values()):raise ValueError('overlap')
    witness=[]
    results=list(curves(rows,witness,('R82pred','R82')))
    a.out.mkdir(parents=True,exist_ok=True)
    proof=a.out/'exact.txt'
    publish_text(proof,'\n'.join(witness)+'\n')
    checked=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(proof.resolve())],
                                   cwd=ROOT/'lean',text=True).strip()
    if checked!=f'shared_quality_PCHIP_curves={3*len(results)}':raise ValueError('curve discrepancy')
    write_csv(a.out/'points.csv',rows)
    write_csv(a.out/'curves.csv',results)
    summary=dict(previous=sha(PAST/'points.csv'),new=a.names,points=len(rows),verified=checked,proof=sha(proof),
                 complete=[r['sequence'] for r in results if r['method']=='R82'],
                 scope=f'32 frames LB only. R82 SPS and reconstruction for new points under R{a.receiver} decoder. No RA tools active.')
    publish_text(a.out/'identity.json',json.dumps(summary,indent=2)+'\n')
    print(summary)


if __name__=='__main__':main()
