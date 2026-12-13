#!/usr/bin/env python3
"""Check all signed upstream decisions, the independent SPS-92 receiver and optional normal encoder."""
import argparse
import csv
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT, sha
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r89_bridge import pictures, curves
from ts_r89_probe import WORK as BASE
from ts_r92_gate import WORK, FIXED


def receive(name):
    m,p=verify(WORK/'wire'/name)
    previous,_=verify(BASE/'wire'/name)
    origin,_,sig,pics,rd=paired(name,'r82')
    n=sig['frames']
    exe=WORK/'native/DecoderApp'
    if (m['inputs']['source']!=previous['outputs']['r89.bin'] or m['inputs']['model']!=sha(FIXED)
            or sha(exe)!=load(exe.parent/'identity.json')['programs']['DecoderApp']
            or n not in (33,65) or (p/'r92.bin').stat().st_size*8!=8*previous['bytes']+m['delta']['total']):
        raise ValueError('R92 input identity')
    out=WORK/'wire'/name/'received'
    out.mkdir(exist_ok=True,parents=True)
    inputs=dict(program=sha(exe),wire=sha(p.parent/'ok.json'),r82=origin['outputs']['stream.bin'])
    if not (out/'ok.json').exists():
        d=Path(tempfile.mkdtemp(prefix='receive_',dir=out))
        log=d/'decode.log'
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with log.open('xb') as f:
            subprocess.run([str(exe),'-b',str(p/'r92.bin')],stdout=f,stderr=subprocess.STDOUT,env=env,
                           cwd=origin['cwd'],check=True,timeout=300)
        if (check_log(log,n,True,True)[0]!=pics or
            any(f'TS R{v} decoder compiled=1 enabled=1' not in log.read_text() for v in (82,85,86,87,89,92))):
            raise ValueError('different reconstructed frames or wrong profile')
        sync_files([log])
        publish_text(out/'ok.json',json.dumps(dict(inputs=inputs,frames=n,attempt=d.name,
                     outputs={log.name:sha(log)}),indent=2)+'\n')
    recorded,trial=verify(out)
    if recorded['inputs']!=inputs or check_log(trial/'decode.log',n,True,True)[0]!=pics:
        raise ValueError('different registered receiving job')
    print('validated',name,n,m['delta']['total'],flush=True)
    return m,p


def summarize(name,fp):
    rec,folder=receive(name)
    detail,knot,receipts=pictures(name,fp)
    orig,_,sig,pics,rd=paired(name,'reference')
    with (folder/'pictures.csv').open() as f:
        additions=list(csv.DictReader(f))
    for item,change in zip(detail,additions,strict=True):
        if int(change['poc'])!=item['poc'] or int(change['base_bits'])!=item['anchor']+item['delta']:
            raise ValueError('wrong coding order or base length')
        if int(change['total'])!=sum(int(change[k]) for k in ('renorm','flush','escape','sps')):
            raise ValueError('unpaid alignment')
    wire=folder/'r92.bin'
    delta=rec['delta']['total']
    vb=8*(wire.stat().st_size-orig['file_bytes'])
    if vb!=knot['actual_delta_bits']+delta or sum(int(x['total']) for x in additions)!=delta:
        raise ValueError('file difference')
    base=orig['vcl_log_bits']
    f=knot['fps']/knot['frames']/1000
    prediction=knot['predicted_delta_bits']+rec['delta_q15']/32768
    knot.update(R89_actual_delta_bits=knot.pop('actual_delta_bits'),R89_predicted_delta_bits=knot.pop('predicted_delta_bits'),
                R89_error_pp=knot.pop('error_pp'),R89_writer=knot.pop('normal'),
                R92=(base+vb)*f,R92pred=(base+prediction)*f,increment_q15=rec['delta_q15'],increment_bits=delta,
                delta_bits=vb,delta_pct=100*vb/base,error_pp=100*(vb-prediction)/base,
                bytes=wire.stat().st_size,writer='repack')
    receipts.update(r92_input=sha(folder.parent/'ok.json'),r92_receive=sha(folder.parent/'received/ok.json'))
    case=WORK/'points'/name/'candidate'
    if (case/'ok.json').is_file():
        m,p=verify(case)
        images,q=check_log(p/'encode.log',sig['frames'],False,True)
        if (pics!=images or check_log(p/'decode.log',sig['frames'],True,True)[0]!=pics or
                any(rd[i][1:]!=q[i][1:] for i in rd) or m['outputs']['stream.bin']!=sha(wire)
                or m['vcl_log_bits']!=base+vb or any(m['signature'][k]!=v for k,v in sig.items())
                or any(f'TS R92 {s}r compiled=1 enabled=1' not in (p/(s+'.log')).read_text()
                       for s in ('encode','decode'))):
            raise ValueError('R92 normal writer did not match')
        knot['writer']='normal+repack'
        receipts['writer']=sha(case/'ok.json')
    return knot,receipts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['receive','report'])
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if len(set(a.names))!=len(a.names):
        p.error('duplicate source')
    if a.mode=='receive':
        for n in a.names:receive(n)
        return
    if not a.out:p.error('need a new --out to publish')
    knots=[];receipts={};witness=[]
    with tempfile.TemporaryDirectory(dir=WORK) as directory:
        proof=Path(directory)/'chain'
        with proof.open('x') as fp:
            for name in a.names:
                row,receipts[name]=summarize(name,fp)
                knots.append(row)
        bridge=subprocess.check_output(['lake','env','lean','--run','CheckWindowCharge.lean',str(proof)],
                                       cwd=ROOT/'lean',text=True).strip()
        expected=f"pictures={sum(v['frames'] for v in knots)} total_bits={sum(v['R89_actual_delta_bits'] for v in knots)}"
        if bridge!=expected:raise ValueError('base charge witness')
    compared=list(curves(knots,witness,('R82','R85','R86','R87','R89','R92pred','R92')))
    a.out.mkdir(exist_ok=True,parents=True)
    signed=dict(R89_bridge=bridge,receipts=receipts,
                mean_absolute_error_pp=statistics.mean(abs(r['error_pp']) for r in knots))
    if compared:
        path=a.out/'rationals.txt'
        publish_text(path,'\n'.join(witness)+'\n')
        val=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(path.resolve())],
                                    cwd=ROOT/'lean',text=True).strip()
        if val!=f'shared_quality_PCHIP_curves={3*len(compared)}':
            raise ValueError('PCHIP witness count')
        signed.update(lean=val,witness=sha(path))
        write_csv(a.out/'curves.csv',compared)
    write_csv(a.out/'points.csv',knots)
    publish_text(a.out/'identity.json',json.dumps(signed,indent=2)+'\n')


if __name__=='__main__':
    main()
