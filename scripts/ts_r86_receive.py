#!/usr/bin/env python3
"""Require a genuine SPS-86 read and compare the exact arithmetic accounting with SPS-85."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_verify import paired
from ts_r86_probe import WORK


def validate(name,folder,exe):
    entry,base,sig,pics,rd=paired(name,'r82')
    old,first=verify(AREA/'wire'/name)
    got,path=verify(folder/name)
    if (got['inputs']['stream']!=sha(base/'stream.bin') or
        old['inputs']['stream']!=got['inputs']['stream'] or old['inputs']['model']!=got['inputs']['model'] or
        load(exe.parent/'identity.json')['programs']['DecoderApp']!=sha(exe)):
        raise ValueError('unregistered inputs')
    dest=folder/name/'received'
    dest.mkdir(parents=True,exist_ok=True)
    source=dict(r85=sha(AREA/'wire'/name/'ok.json'),r86=sha(folder/name/'ok.json'),
                decoder=sha(exe),base=sha(AREA/'points'/name/'r82/ok.json'))
    if (dest/'ok.json').is_file():
        if verify(dest)[0]['inputs']!=source:
            raise ValueError('input changed')
    else:
        out=Path(tempfile.mkdtemp(prefix='trial_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        for version,stream in [(82,base/'stream.bin'),(85,first/'r85.bin'),(86,path/'r86.bin')]:
            log=out/f'v{version}.log'
            with log.open('xb') as f:
                subprocess.run([str(exe),'-b',str(stream)],stdout=f,stderr=subprocess.STDOUT,
                               cwd=entry['cwd'],env=env,check=True,timeout=300)
            if (f'TS R86 decoder compiled=1 enabled={int(version==86)}' not in log.read_text() or
                f'TS R85 decoder compiled=1 enabled={int(version>=85)}' not in log.read_text() or
                check_log(log,sig['frames'],True,True)[0]!=pics):
                raise ValueError(f'wrong SPS or picture for version {version}')
        logs=sorted(out.glob('v*.log'))
        sync_files(logs)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=source,attempt=out.name,frames=sig['frames'],
                     outputs={p.name:sha(p) for p in logs}),indent=2)+'\n')
    delta={k:got['delta'][k]-old['delta'][k] for k in old['delta']}
    if (sum(delta[k] for k in ['renorm','flush','escape','sps'])!=delta['total'] or
            8*((path/'r86.bin').stat().st_size-(first/'r85.bin').stat().st_size)!=delta['total']):
        raise ValueError('inconsistent bit accounting')
    print(name,'R86 vs R85',delta,flush=True)
    return dict(name=name,frames=sig['frames'],r82_bits=entry['vcl_log_bits'],
                r85_bits=entry['vcl_log_bits']+old['delta']['total'],
                r86_bits=entry['vcl_log_bits']+got['delta']['total'],**delta),source


def writer(name):
    c,folder=verify(WORK/'points'/name/'candidate')
    m,path=verify(WORK/'wire'/name)
    _a,_b,sig,pics,rd=paired(name,'r82')
    n=m['frames']
    if any(c['signature'][k]!=v for k,v in sig.items()):
        raise ValueError('candidate used different inputs')
    received,test=check_log(folder/'encode.log',n,False,True)
    if (sha(folder/'stream.bin')!=sha(path/'r86.bin') or received!=pics or
        check_log(folder/'decode.log',n,True,True)[0]!=pics or
        'TS R86 encoder compiled=1 enabled=1' not in (folder/'encode.log').read_text() or
        'TS R86 decoder compiled=1 enabled=1' not in (folder/'decode.log').read_text() or
        any(test[k][1:]!=rd[k][1:] for k in rd)):
        raise ValueError('normal R86 encoding differs')
    return dict(receipt=sha(WORK/'points'/name/'candidate/ok.json'),sha=sha(path/'r86.bin'),
                frames=n,normal_bytes=c['file_bytes'],times=c['times'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--writer',action='store_true')
    a=p.parse_args()
    rows=[];ids={}
    for name in a.names:
        x,ids[name]=validate(name,WORK/'wire',WORK/'native/DecoderApp')
        rows.append(x)
        if a.writer:
            ids[name]['writer']=writer(name)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(ids,indent=2)+'\n')
