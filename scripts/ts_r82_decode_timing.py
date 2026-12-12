#!/usr/bin/env python3
"""Time normal Current, R69 and R82 decoders in balanced complete blocks on one physical CPU."""
import argparse
from itertools import permutations
import json
import math
import os
from pathlib import Path
import resource
import statistics
import subprocess
import tempfile
import time

from check_bugfix_anchor import check_log
from ts_durable_result import sync_files
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def cpu():
    t=resource.getrusage(resource.RUSAGE_CHILDREN)
    return t.ru_utime+t.ru_stime


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    affinity=sorted(os.sched_getaffinity(0));boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if len(affinity)!=1:raise ValueError('use a single named core for matched timing')
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
    times=[];summaries=[];receipts=[]
    for name in a.names:
        ref,native=read_arm(folder(name),'reference');n=ref['signature']['frames']
        r82=ROOT/'runs/ts_r82/wire'/name;m=json.loads((r82/'wire.json').read_text())
        arms={'Current':(Path(ref['decode'][0]),native/'stream.bin'),'R69':(ROOT/'runs/ts_r69/native_v1/DecoderApp',ROOT/'runs/ts_r69/wire'/name/'wire_m28.bin'),
              'R82':(ROOT/'runs/ts_r82/sealed_native/programs/DecoderApp',r82/m['active_stream'])}
        md=check_log(native/'encode.log',n,False,False)[0]
        if not (r82/'received.json').is_file() or sha(arms['R82'][1])!=m['files'][m['active_stream']]:raise ValueError('unverified timed R82 input')
        sigs={k:[sha(b),sha(s)] for k,(b,s) in arms.items()}
        for trial,order in enumerate([tuple(arms),*permutations(arms)]):
            d=w/name/f'block_{trial}';d.mkdir(parents=True,exist_ok=True);ok=d/'ok.json'
            sig=dict(name=name,frames=n,cpu=affinity,order=order,programs=sigs)
            if not ok.is_file():
                attempt=Path(tempfile.mkdtemp(prefix='trial_',dir=d));rows=[];files={}
                for pos,k in enumerate(order):
                    exe,stream=arms[k];log=attempt/(k+'.log')
                    with log.open('xb') as dst:
                        start=time.monotonic();c=cpu()
                        subprocess.run([str(exe),'-b',str(stream)],cwd=ref['cwd'],stdout=dst,stderr=subprocess.STDOUT,env=env,check=True,timeout=300)
                        used=cpu()-c;wall=time.monotonic()-start
                    if check_log(log,n,True,k!='Current')[0]!=md:raise ValueError('different timed reconstruction')
                    rows.append(dict(name=name,block=trial,position=pos,arm=k,cpu=used,wall=wall,boot=boot))
                    files[log.name]=sha(log)
                sync_files(attempt/k for k in files)
                publish(ok,json.dumps(dict(inputs=sig,attempt=attempt.name,rows=rows,files=files),indent=2)+'\n')
            registered=json.loads(ok.read_text())
            if registered['inputs']!=json.loads(json.dumps(sig)) or any(sha(d/registered['attempt']/k)!=h for k,h in registered['files'].items()):
                raise ValueError('different completed crossover block')
            if len({r['boot'] for r in registered['rows']})!=1:raise ValueError('partial block crosses a kernel restart')
            if trial:times.extend(registered['rows'])
            receipts.append(sha(ok))
        selected=[r for r in times if r['name']==name]
        for old,new in [('Current','R69'),('Current','R82'),('R69','R82')]:
            col={k:[v['cpu'] for v in selected if v['arm']==k] for k in (old,new)}
            ratios=[q/t for t,q in zip(col[old],col[new])]
            summaries.append(dict(name=name,reference=old,candidate=new,matched_blocks=len(ratios),cpu_ratio=100*sum(col[new])/sum(col[old]),
                geometric_ratio=100*math.exp(statistics.mean(map(math.log,ratios))),min_ratio=100*min(ratios),max_ratio=100*max(ratios)))
    write_csv(out/'times.csv',times);write_csv(out/'ratios.csv',summaries)
    publish(out/'identity.json',json.dumps(dict(affinity=affinity,design='one excluded warmup triple, six permutations, ordinary uninstrumented decoders, each complete triple on one boot',
        blocks=receipts),indent=2)+'\n')


if __name__=='__main__':
    main()
