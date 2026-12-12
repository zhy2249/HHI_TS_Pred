#!/usr/bin/env python3
"""Time official and active normal encoders on the same physical core and verify the entire expected bitstream."""
import argparse
import json
import os
import resource
import subprocess
import tempfile
import time
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_results import publish,read_arm,write_csv
from ts_durable_result import sync_files
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def cpu():
    a=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('name');p.add_argument('--order',choices=('RA','AR','RAAR','ARRA'),required=True)
    p.add_argument('--historical-off',action='store_true',help='require a SHA-verified candidate built without the legacy runtime family')
    p.add_argument('--reuse-first',type=Path,help='verified real preceding timing receipt on this same boot and CPU')
    p.add_argument('--active',required=True,type=Path);p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r66/wire')
    p.add_argument('--version',type=int,choices=(66,69,72,82),default=66)
    p.add_argument('--mode',type=int,default=7);p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    affinity=sorted(os.sched_getaffinity(0));boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if len(affinity)!=1:raise ValueError('must compare on one fixed CPU')
    if a.historical_off:
        from ts_codec_banner import verify_historical_off
        for app in ('EncoderApp','DecoderApp'):verify_historical_off(a.active.parent/app)
    m,d=read_arm(folder(a.name),'reference');frames=int(m['signature']['frames'])
    match,_=check_log(d/'encode.log',frames,False,False);rows=[]
    for i,label in enumerate(a.order):
        base=w/str(i);base.mkdir(exist_ok=True);ok=base/'ok.json';official=label=='R'
        exe=Path(m['encode'][0]) if official else a.active.resolve()
        expected=d/'stream.bin' if official else a.wire/a.name/f'wire_m{4*a.mode}.bin'
        if not official and a.version==82:
            if a.mode!=7:raise ValueError('the registered R82 comparison uses joint mode 7')
            directory=a.wire/a.name;receipt=json.loads((directory/'wire.json').read_text())
            expected=directory/receipt['active_stream']
            if receipt['inputs']['original']!=sha(d/'stream.bin') or sha(expected)!=receipt['files'][receipt['active_stream']]:
                raise ValueError('R82 paid stream differs from the registered native source')
        signature=dict(label=label,exe=sha(exe),expected=sha(expected),cpu=affinity,frames=frames,settings=m['signature'],version=a.version)
        if not i and a.reuse_first:
            old=json.loads(a.reuse_first.read_text());sig=old['signature'];d0=a.reuse_first.parent/old['attempt']
            fields=('label','exe','expected','cpu','frames','settings')
            if (any(sig.get(k)!=signature.get(k) for k in fields) or (not official and sig.get('version')!=a.version)
                or old['row'].get('boot_id')!=boot or sha(d0/'stream.bin')!=signature['expected']
                or sha(d0/'encode.log')!=old['log'] or check_log(d0/'encode.log',frames,False,not official and not a.historical_off)[0]!=match):
                raise ValueError('prior point does not match this boot, CPU or coding state')
            rows.append(dict(old['row'],position=0));continue
        if ok.exists():
            info=json.loads(ok.read_text())
            if signature!=info['signature'] or sha(base/info['attempt']/'stream.bin')!=signature['expected']:raise ValueError('old timing point differs')
            rows.append(info['row']);continue
        sub=Path(tempfile.mkdtemp(prefix='attempt_',dir=base));cmd=list(m['encode']);cmd[0]=str(exe);cmd[cmd.index('-b')+1]=str(sub/'stream.bin')
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))}
        if not official:env[f'TS_R{a.version}_MODE']=str(a.mode)
        with (sub/'encode.log').open('xb') as log,(sub/'encode.stderr').open('xb') as err:
            t=cpu();st=time.monotonic();subprocess.run(cmd,env=env,cwd=m['cwd'],stdout=log,stderr=err,timeout=frames*240,check=True)
            u=cpu()-t;v=time.monotonic()-st
        if sha(sub/'stream.bin')!=signature['expected'] or check_log(sub/'encode.log',frames,False,not official and not a.historical_off)[0]!=match:raise ValueError('normal timing output differs')
        decoder=exe.parent/'DecoderApp';decode=[str(decoder),'-b',str(sub/'stream.bin')]
        with (sub/'decode.log').open('xb') as log:
            t=cpu();subprocess.run(decode,cwd=m['cwd'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=frames*20,check=True);dec_cpu=cpu()-t
        if check_log(sub/'decode.log',frames,True,not official and not a.historical_off)[0]!=match:raise ValueError('timed encoder cannot be independently decoded')
        row=dict(name=a.name,position=i,arm=label,frames=frames,cpu=u,wall=v,decode_cpu=dec_cpu,matched_md5=frames,stream=signature['expected'],boot_id=boot)
        sync_files(sub/k for k in ('stream.bin','encode.log','encode.stderr','decode.log'))
        publish(ok,json.dumps(dict(signature=signature,attempt=sub.name,command=cmd,row=row,log=sha(sub/'encode.log')),indent=2)+'\n');rows.append(row)
    epochs=[r.get('boot_id','unrecorded') for r in rows]
    for r in rows:r.setdefault('boot_id','unrecorded')
    write_csv(out/'times.csv',rows)
    r=[x for x in rows if x['arm']=='R'];t=[x for x in rows if x['arm']=='A']
    write_csv(out/'summary.csv',[dict(name=a.name,order=a.order,cpu=affinity[0],pairs=len(r),same_boot=bool(len(set(epochs))==1 and epochs[0]!='unrecorded'),cpu_ratio=100*sum(x['cpu'] for x in t)/sum(x['cpu'] for x in r),
        wall_ratio=100*sum(x['wall'] for x in t)/sum(x['wall'] for x in r))])


if __name__=='__main__':main()
