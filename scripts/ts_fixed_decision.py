#!/usr/bin/env python3
"""Run one active entropy-only candidate on the exact inputs and command of a verified reference."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_r20_results import read_arm
from ts_r20_window import ROOT, sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path)
    p.add_argument('--mask',type=int,choices=range(4),required=True)
    p.add_argument('--bin',type=Path,default=ROOT/'build/r24/bin')
    p.add_argument('--out',type=Path,default=ROOT/'runs/ts_r24/windows')
    args=p.parse_args()
    ref,anchor=read_arm(args.case.resolve(),'reference')
    sig=ref['signature']
    enc,dec=[(args.bin/n).resolve() for n in ('EncoderApp','DecoderApp')]
    signature=dict(reference=sig,encoder=sha(enc),decoder=sha(dec),r24=args.mask)
    case=args.out.resolve()/args.case.name/f'm{args.mask}'
    case.mkdir(parents=True,exist_ok=True)
    with (case/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ok=case/'ok.json'
        if ok.exists():
            receipt=json.loads(ok.read_text())
            if receipt['signature']!=signature or any(sha(case/receipt['attempt']/n)!=h for n,h in receipt['outputs'].items()):
                raise ValueError('changed binary or output on resume')
            print(f'verified {ok}');return
        work=Path(tempfile.mkdtemp(prefix='attempt_',dir=case))
        stream=work/'stream.bin'
        cmd=list(ref['encode']);cmd[0]=str(enc);cmd[cmd.index('-b')+1]=str(stream)
        for path,expected in sig['identity'].items():
            if path.endswith(('.yuv','.cfg')) and sha(Path(path))!=expected:raise ValueError(f'changed {path}')
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        env['TS_R24_MODE']=str(args.mask)
        decode=[str(dec),'-b',str(stream)]
        metadata=dict(signature=signature,attempt=work.name,encode=cmd,decode=decode,cwd=ref['cwd'],
                      affinity=sorted(os.sched_getaffinity(0)),env={'TS_R24_MODE':str(args.mask)})
        (work/'plan.json').write_text(json.dumps(metadata,indent=2)+'\n')
        for action,tag in [(cmd,'encode'),(decode,'decode')]:
            with (work/f'{tag}.log').open('x') as f,(work/f'{tag}.stderr').open('x') as e:
                subprocess.run(action,cwd=ref['cwd'],env=env,stdout=f,stderr=e,timeout=7200,check=True)
        text=(work/'encode.log').read_text()
        if not re.search(fr'TS R24 compiled=[123] mask={args.mask} quant=Current',text):raise ValueError('wrong R24 role')
        seen,rd=check_log(work/'encode.log',32,False,True)
        decoded,_=check_log(work/'decode.log',32,True,True)
        expected,base=check_log(anchor/'encode.log',32,False,False)
        if seen!=decoded:raise ValueError('encoder/decoder reconstruction mismatch')
        bad=[i for i in base if seen[i]!=expected[i] or rd[i][1:]!=base[i][1:]]
        frames=[dict(poc=i,anchor=int(base[i][0]),test=int(rd[i][0]),same_rec=i not in bad) for i in base]
        metadata.update(mismatch=bad,frames=frames,reference_stream=sha(anchor/'stream.bin'),
                        stream_delta_bits=8*(stream.stat().st_size-(anchor/'stream.bin').stat().st_size))
        metadata['outputs']={n:sha(work/n) for n in ('encode.log','encode.stderr','decode.log','decode.stderr','stream.bin','plan.json')}
        receipt=work/'receipt.json';receipt.write_text(json.dumps(metadata,indent=2)+'\n')
        os.link(receipt,ok)
        print(f'encoded {ok}, reconstruction mismatches={bad}, file delta={metadata["stream_delta_bits"]} bits')


if __name__=='__main__':main()
