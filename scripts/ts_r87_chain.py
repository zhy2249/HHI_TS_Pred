#!/usr/bin/env python3
"""One signed R82 input through the three frozen policies. No further search or quantization."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r85_fit import TRAIN,data,evaluate
from ts_r85_probe import AREA,probe
from ts_r85_mirror import mirror
from ts_r85_verify import receive,compare,paired
from ts_r86_boundary import BASE,study
from ts_r86_probe import WORK as R86,probe as edge_probe
from ts_r86_receive import validate
from ts_r87_wire import WORK,FIT,recode
from ts_r87_probe import observe


def replay(name):
    if name in TRAIN:
        raise ValueError('the initial training cases are already registered')
    ready=AREA/'points'/name/'r82/ok.json'
    m=load(ready)
    n=m['signature']['frames']
    if not (m['signature']['configuration']=='RA' and n in (33,65)):
        raise ValueError('RA short windows only')
    src=WORK/'check'/name
    probe(AREA/'points',name,AREA/'observer/DecoderApp',AREA/'observed')
    evaluate({name:data(AREA/'observed',name)},load(BASE)['masses'],src/'r85',False,
             dict(frozen=sha(BASE),source=sha(AREA/'observed'/name/'ok.json')))
    mirror(name,BASE,AREA/'mirror/DecoderApp',AREA/'wire')
    receive(name,AREA/'native/DecoderApp',AREA/'wire')
    edge_probe(name)
    study([name],src/'r86',wire=True)
    validate(name,R86/'wire',R86/'native/DecoderApp')
    observe(name)
    subprocess.run(['python3','-B',str(ROOT/'scripts/ts_r87_pool.py'),'test',name,
                    '--model',str(FIT),'--out',str(src/'r87')],check=True,cwd=ROOT,timeout=180)
    recode(name)


def receiver(name):
    orig,path,sig,md,rd=paired(name,'r82')
    n=sig['frames']
    base=WORK/'wire'/name
    rec,where=verify(base)
    prev,_=verify(R86/'wire'/name)
    exe=WORK/'native/DecoderApp'
    if (rec['inputs']['sps86']!=prev['outputs']['r86.bin'] or rec['inputs']['probabilities']!=sha(FIT)
          or load(exe.parent/'identity.json')['programs'][exe.name]!=sha(exe)):
        raise ValueError('wrong profiles')
    result=base/'received'
    result.mkdir(parents=True,exist_ok=True)
    registration=dict(decoder=sha(exe),source=sha(base/'ok.json'),r82=sha(AREA/'points'/name/'r82/ok.json'))
    if not (result/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='decode_',dir=result))
        log=out/'decode.log'
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with log.open('xb') as f:
            subprocess.run([str(exe),'-b',str(where/'r87.bin')],cwd=orig['cwd'],stdout=f,stderr=f,env=env,timeout=270,check=True)
        if ('TS R87 decoder compiled=1 enabled=1' not in log.read_text()
             or check_log(log,n,True,True)[0]!=md):
            raise ValueError('SPS 87 mismatch')
        sync_files([log])
        publish_text(result/'ok.json',json.dumps(dict(inputs=registration,attempt=out.name,pictures=n,
                    outputs={log.name:sha(log)}),indent=2)+'\n')
    accepted,folder=verify(result)
    if accepted['inputs']!=registration or check_log(folder/'decode.log',n,True,True)[0]!=md:
        raise ValueError('wrong received stream')
    print(name,'SPS 87 matched frames',n,flush=True)


def account(name):
    receiver(name)
    m,p,sig,pics,rd=paired(name,'r82')
    current=compare(name,AREA/'wire',True)
    wire=WORK/'wire'/name
    x,folder=verify(wire)
    y,_=verify(R86/'wire'/name)
    if x['delta82']!=y['delta']['total']+x['delta']['total']:
        raise ValueError('version deltas disagree')
    bits=current['current_bits']
    d82=current['r82_vs_current_bits']
    d85=current['r85_vs_current_bits']
    d86=d82+y['delta']['total']
    d87=d82+x['delta82']
    actual='repack'
    signed=dict(anchor=sha(AREA/'points'/name/'reference/ok.json'),r82=sha(AREA/'points'/name/'r82/ok.json'),
                r85=sha(AREA/'wire'/name/'ok.json'),r86=sha(R86/'wire'/name/'ok.json'),
                r87=sha(wire/'ok.json'),received=sha(wire/'received/ok.json'))
    dest=WORK/'points'/name/'candidate'
    if (dest/'ok.json').exists():
        c,trial=verify(dest)
        cm,cr=check_log(trial/'encode.log',sig['frames'],False,True)
        if (any(c['signature'][k]!=v for k,v in sig.items()) or
            c['outputs']['stream.bin']!=x['outputs']['r87.bin'] or cm!=pics or
            any(rd[k][1:]!=cr[k][1:] for k in rd) or c['vcl_log_bits']!=bits+d87 or
            check_log(trial/'decode.log',sig['frames'],True,True)[0]!=cm or
            any(f'TS R87 {s}r compiled=1 enabled=1' not in (trial/(s+'.log')).read_text() for s in ('encode','decode'))):
            raise ValueError('normal R87 writer differs')
        signed['writer']=sha(dest/'ok.json')
        actual='normal+repack'
    return dict(name=name,frames=sig['frames'],qp=sig['qp'],current_bits=bits,delta82=d82,
                delta85=d85,delta86=d86,delta87=d87,pct87=d87*100/bits,
                increment_q15=x['delta']['frac_q15'],increment_bits=d87-d86,writer=actual),signed


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['replay','receive','report'])
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    rows=[];signatures={}
    for name in a.names:
        if a.mode=='replay':
            replay(name)
        elif a.mode=='receive':
            receiver(name)
        else:
            row,signatures[name]=account(name)
            print(row,flush=True)
            rows.append(row)
    if rows:
        a.out.mkdir(parents=True,exist_ok=True)
        write_csv(a.out/'points.csv',rows)
        publish_text(a.out/'identity.json',json.dumps(signatures,indent=2)+'\n')
