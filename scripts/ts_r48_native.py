#!/usr/bin/env python3
"""Run signed Current and R48 normal entry points, retain per-POC rate, quality, and independent decode receipts."""
import argparse
import csv
import fcntl
import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_r20_results import read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def run(name,mode,frames,binaries,root):
    ref,anchor=read_arm(folder(name),'reference');s=ref['signature']
    identity={str(p):sha(p) for p in [binaries/'EncoderApp',binaries/'DecoderApp']}
    for file,digest in s['identity'].items():
        if file.endswith(('.yuv','.cfg')) and sha(Path(file))!=digest:raise ValueError('changed input/config')
    sig=dict(case=name,mask=mode,frames=frames,reference=s['anchor'],anchor=sha(anchor/'stream.bin'),
        binaries=identity,scope='CTU-deferred signed magnitudes; native quantization and encoder mode estimation')
    case=root/name/f'm{mode}_f{frames}';case.mkdir(parents=True,exist_ok=True);ok=case/'ok.json'
    with (case/'.running').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if ok.exists():
            saved=json.loads(ok.read_text())
            if saved['signature']!=sig or any(sha(case/saved['attempt']/k)!=v for k,v in saved['outputs'].items()):raise ValueError('receipt differs')
            return saved
        work=Path(tempfile.mkdtemp(prefix='attempt_',dir=case))
        stream=work/'stream.bin';enc=list(ref['encode']);enc[0]=str(binaries/'EncoderApp');enc[enc.index('-b')+1]=str(stream)
        enc[enc.index('-f')+1]=str(frames);dec=[str(binaries/'DecoderApp'),'-b',str(stream)]
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        info=dict(signature=sig,attempt=work.name,cwd=ref['cwd'],enc=enc,dec=dec,cpu=sorted(os.sched_getaffinity(0)),
              frozen=sha(ROOT/'docs/experiments/results/r48_paired/development/frozen.json'))
        (work/'plan.json').write_text(json.dumps(info,indent=2)+'\n')
        times={}
        for key,cmd in [('encode',enc),('decode',dec)]:
            with (work/(key+'.log')).open('xb') as o,(work/(key+'.stderr')).open('xb') as e:
                start=time.monotonic()
                subprocess.run(cmd,cwd=ref['cwd'],env={**env,**({'TS_R48_MODE':str(mode)} if key=='encode' else {})},
                               stdout=o,stderr=e,check=True,timeout=7200)
                times[key]=time.monotonic()-start
        em,rd=check_log(work/'encode.log',frames,False,True);dm,_=check_log(work/'decode.log',frames,True,True)
        am,ar=check_log(anchor/'encode.log',32,False,False)
        if em!=dm:raise ValueError('R48 normal encoder/decoder reconstruction mismatch')
        pic=[dict(poc=i,anchor_bits=int(ar[i][0]),test_bits=int(v[0]),Y=v[1],U=v[2],V=v[3],
              anchor_Y=ar[i][1],anchor_U=ar[i][2],anchor_V=ar[i][3],same_md5=int(am[i]==em[i]))
              for i,v in rd.items()]
        write_csv(work/'pictures.csv',pic)
        info.update(wall_seconds=times,verified_frames=len(dm),same_anchor_md5=sum(x['same_md5'] for x in pic),
             same_anchor_quality=sum(v[1:]==ar[k][1:] for k,v in rd.items()),delta_picture_bits=sum(x['test_bits']-x['anchor_bits'] for x in pic),
             file_bits=stream.stat().st_size*8,reference_file_bits=(anchor/'stream.bin').stat().st_size*8 if frames==32 else None)
        if mode==0 and frames==32 and sha(stream)!=s.get('stream',ref['outputs']['stream.bin']):raise ValueError('off build differs from the retrained Current')
        info['outputs']={k:sha(work/k) for k in ('plan.json','stream.bin','encode.log','decode.log','encode.stderr','decode.stderr','pictures.csv')}
        dst=work/'receipt.json';dst.write_text(json.dumps(info,indent=2)+'\n');os.link(dst,ok)
        return info


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--mode',required=True,type=int,choices=range(4))
    p.add_argument('--frames',type=int,choices=[1,4,32],default=32);p.add_argument('--binaries',type=Path,default=ROOT/'build/r48-native/bin')
    p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r48/native');a=p.parse_args()
    for n in a.names:
        v=run(n,a.mode,a.frames,a.binaries.resolve(),a.work.resolve());print(n,v['verified_frames'],v['same_anchor_md5'],v['delta_picture_bits'],flush=True)


if __name__=='__main__':main()
