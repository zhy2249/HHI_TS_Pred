#!/usr/bin/env python3
"""Check the normal R82 encoder against the paid mirror and independent Current, preserving its live state on interruption."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import sync_files
from ts_native_checkpoint import run,saves
from ts_r20_results import publish,read_arm
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('name');p.add_argument('--out',required=True,type=Path)
    p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r82/normal');a=p.parse_args()
    s=ROOT/'runs/ts_r82/sealed_native';programs=s/'programs';seal=json.loads((s/'ok.json').read_text())
    if '-DJVET_BJUT_TS_R82=1' not in seal['inputs']['compiler_features'] or any(sha(programs/k)!=v for k,v in seal['programs'].items()):raise ValueError('wrong sealed normal programs')
    w=a.work.resolve()/a.name;w.mkdir(parents=True,exist_ok=True);a.out.parent.mkdir(parents=True,exist_ok=True)
    ref,source=read_arm(folder(a.name),'reference');n=ref['signature']['frames']
    alt=ROOT/'runs/ts_r82/wire'/a.name;registered=json.loads((alt/'wire.json').read_text());expected=alt/registered['active_stream']
    if sha(expected)!=registered['files'][registered['active_stream']] or registered['inputs']['original']!=sha(source/'stream.bin'):
        raise ValueError('unregistered paid comparison')
    identity=dict(encoder=sha(programs/'EncoderApp'),decoder=sha(programs/'DecoderApp'),reference=sha(folder(a.name)/'reference/ok.json'),
                  expected_stream=sha(expected),wire=sha(alt/'wire.json'),frames=n)
    with (w/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if a.out.exists():
            d=json.loads(a.out.read_text());path=w/d['attempt']
            if d['identity']!=identity or any(sha(path/k)!=v for k,v in d['outputs'].items()):raise ValueError('completed normal R82 point changed')
            return
        saved=[x for x in w.glob('encode_*') if saves(x) or (x/'checkpoints/native_done.json').is_file()]
        if len(saved)>1:raise ValueError('ambiguous native recovery attempts')
        part=saved[0] if saved else Path(tempfile.mkdtemp(prefix='encode_',dir=w))
        stream=part/'stream.bin';cmd=list(ref['encode']);cmd[0]=str(programs/'EncoderApp');cmd[cmd.index('-b')+1]=str(stream)
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))};env['TS_R82_MODE']='7'
        publish(part/'plan.json',json.dumps(dict(command=cmd,cwd=ref['cwd'],environment={'TS_R82_MODE':'7'},identity=identity),indent=2)+'\n')
        native=run(part,cmd,env,ref['cwd'],ROOT/'runs/ts_recovery_20261212_boot/dmtcp-local/bin',37)
        if sha(stream)!=identity['expected_stream']:raise ValueError('ordinary encoder differs from independently paid stream')
        m0,rd0=check_log(source/'encode.log',n,False,False);m1,rd1=check_log(part/'encode.log',n,False,True)
        if m0!=m1 or any(rd0[i][1:]!=rd1[i][1:] for i in rd0):raise ValueError('ordinary encoder decisions changed reconstruction')
        measured=sum(int(rd1[i][0])-int(rd0[i][0]) for i in rd0)
        if measured!=registered['r82_total_delta_bits']:raise ValueError('native rate summary differs from real arithmetic files')
        dlog=part/'decode.log'
        with dlog.open('wb') as f:subprocess.run([str(programs/'DecoderApp'),'-b',str(stream)],env={k:v for k,v in env.items() if k!='TS_R82_MODE'},stdout=f,stderr=subprocess.STDOUT,check=True)
        if check_log(dlog,n,True,True)[0]!=m0:raise ValueError('normal independent reconstruction differs')
        files=('stream.bin','plan.json','encode.log','encode.stderr','decode.log','checkpoints/native_done.json')
        sync_files(part/k for k in files)
        publish(a.out,json.dumps(dict(name=a.name,identity=identity,attempt=part.name,outputs={k:sha(part/k) for k in files},
            matched_native_pictures=n,same_hex_quality=n,native_delta_bits=measured,checkpoint_timing=native['timing_class'],
            ordinary_timing_eligible=False,formal_full_points=0),indent=2)+'\n')


if __name__=='__main__':
    main()
