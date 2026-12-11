#!/usr/bin/env python3
"""Verify the eight R66 arithmetic bitstreams with the normal SPS-driven decoder."""
import argparse
import csv
import json
import os
import subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r66/wire')
    p.add_argument('--historical-off',action='store_true',help='require verified historical-off binary identity')
    p.add_argument('--source',type=Path,nargs='+',required=True);p.add_argument('--decoder',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);exe=a.decoder.resolve()
    if a.historical_off:
        from ts_codec_banner import verify_historical_off
        verify_historical_off(exe)
    signature=sha(exe);env={k:v for k,v in os.environ.items() if not k.startswith(('HHI_R','TS_'))};rows=[];sets={}
    for source in a.source:
        case_ids={i['name']:i for i in json.loads((source/'identity.json').read_text())}
        for v in csv.DictReader((source/'wire.csv').open()):
            frames=int(v['segments']);mask=int(v['mask']);name=f"{v['sequence']}_s{v['start']}_q{v['qp']}"+(f'_f{frames}' if frames!=32 else '')
            _,base=read_arm(folder(name),'reference');stream=a.wire/name/f'wire_m{mask}.bin';b=base/'stream.bin'
            if sha(stream)!=v['stream_sha'] or sha(b)!=case_ids[name]['source'] or 8*(stream.stat().st_size-b.stat().st_size)!=int(v['file_delta_bits']):
                raise ValueError('unmatched submitted stream or size')
            d=w/name;d.mkdir(exist_ok=True);log=d/f'decode_{mask}.log';ok=d/f'check_{mask}.json'
            expected=dict(codec=signature,stream=v['stream_sha'],source=sha(b))
            if ok.is_file():
                old=json.loads(ok.read_text())
                if old['inputs']!=expected or old['log']!=sha(log):raise ValueError('immutable verification conflicts')
            else:
                with log.open('w') as fp:
                    rc=subprocess.run([str(exe),'-b',str(stream)],env=env,stdout=fp,stderr=subprocess.STDOUT)
                if rc.returncode:raise ValueError(f'{name}, mask {mask}: decoder failed, see {log}')
            if check_log(log,frames,True,not a.historical_off)[0]!=check_log(base/'encode.log',frames,False,False)[0]:
                raise ValueError(f'{name}, mask {mask}: reconstructed planes differ')
            if not ok.exists():publish(ok,json.dumps(dict(inputs=expected,log=sha(log)))+'\n')
            rows.append(dict(name=name,mask=mask,decoded_pics=frames,stream=v['stream_sha'],native_log=sha(log),file_delta_bits=int(v['file_delta_bits'])))
            sets.setdefault(name,set()).add(mask)
    if any(x!=set(range(0,32,4)) for x in sets.values()):raise ValueError('incomplete factorial')
    write_csv(out/'checked.csv',rows)
    publish(out/'identity.json',json.dumps(dict(decoder=signature,logs=str(w),inputs={str(x):sha(x/'wire.csv') for x in a.source}),indent=2)+'\n')


if __name__=='__main__':main()
