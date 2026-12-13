#!/usr/bin/env python3
"""Receive only the existing 32-picture LB samples with the new decoder. Do not construct any prefix."""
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
from ts_r82_speed import registered_stream
from ts_r85_point import verify,load
from ts_r89_probe import WORK
from ts_target_scope import eligible


def verify_lb(old,out,version=89):
    rows=[];proof=[]
    identity=old/'docs/experiments/results/r82_target/normal_receiver/identity.json'
    work=WORK.parent/f'ts_r{version}'
    exe=work/'native/DecoderApp'
    if load(exe.parent/'identity.json')['programs']['DecoderApp']!=sha(exe):
        raise ValueError('unregistered program')
    for entry in load(identity)['points']:
        name=entry['name']
        prior=old/'runs/ts_r82/wire'/name
        if (name.startswith('full_') or load(prior/'wire.json')['frames']!=32 or
            not eligible('LB',name.split('_s',1)[0])):
            continue
        streams,pictures=registered_stream(old,entry)
        if len(pictures)!=32:
            raise ValueError('wrong short duration')
        folder=work/'lb'/name
        folder.mkdir(exist_ok=True,parents=True)
        ok=folder/'ok.json'
        inputs=dict(decoder=sha(exe),entry=entry,stream=sha(streams['r82']))
        if not ok.is_file():
            trial=Path(tempfile.mkdtemp(prefix='run_',dir=folder))
            log=trial/'decode.log'
            env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
            with log.open('xb') as f:
                subprocess.run([str(exe),'-b',str(streams['r82'])],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
            if check_log(log,32,True,True)[0]!=pictures:
                raise ValueError('decoder mismatch')
            sync_files([log])
            publish_text(ok,json.dumps(dict(inputs=inputs,attempt=trial.name,outputs={'decode.log':sha(log)}),indent=2)+'\n')
        result,trial=verify(folder)
        text=(trial/'decode.log').read_text()
        if (result['inputs']!=inputs or check_log(trial/'decode.log',32,True,True)[0]!=pictures or
            'TS R82 decoder compiled=1 enabled=1 mask=7' not in text or
            not all(f'TS R{v} decoder compiled=1 enabled=0' in text for v in (85,86,87,89,92,100,102,109,114) if v<=version)):
            raise ValueError('inconsistent profile')
        rows.append(dict(window=name,frames=32,r82_bytes=streams['r82'].stat().st_size,sha256=sha(streams['r82']),
                         current_md5_equal=32,ra_tools='off'))
        proof.append(dict(name=name,receipt=sha(ok)))
    if not rows:
        raise ValueError('no registered short windows')
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'read.csv',rows)
    publish_text(out/'identity.json',json.dumps(dict(original=sha(identity),decoder=sha(exe),
                 windows=len(rows),frames=32*len(rows),proof=proof),indent=2)+'\n')
    print('LB compatibility',len(rows),32*len(rows),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--old',type=Path,required=True)
    p.add_argument('--version',type=int,choices=[89,92,100,102,109,114],default=89)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    verify_lb(a.old.resolve(),a.out.resolve(),a.version)
