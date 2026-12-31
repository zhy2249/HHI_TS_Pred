"""Same-host paired CPU samples. Never time replay, audit, checkpointed or resumed runs."""
import os
import re
import subprocess
from pathlib import Path
import hashlib
import json
import argparse
import time
from statistics import median,mean
import numpy as np
from evaluate import RUN,DEFAULT,ROOT,check,sha,save,observations

CASES=['BQMall_s256_q22','FourPeople_s352_q22','RaceHorsesC_s128_q27','BQMall_s256_q37','FourPeople_s352_q37']
ENC=[('BQMall',64),('FourPeople',96)]
def call(log,command):
    env={k:v for k,v in os.environ.items() if not k.startswith(('HHI_ATG','TS_','GEOM_','DMTCP_'))}
    start=time.perf_counter_ns()
    with log.open('w') as f:
        p=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=env)
        _,status,usage=os.wait4(p.pid,0)
        p.returncode=os.waitstatus_to_exitcode(status)
        if p.returncode!=0:raise RuntimeError(f'failed {log}')
    elapsed=(time.perf_counter_ns()-start)*1e-9
    return dict(user=usage.ru_utime,system=usage.ru_stime,cpu=usage.ru_utime+usage.ru_stime,wall=elapsed)

def trial(a,kind,item,block):
    tag=item if kind=='decode' else item[0]
    folder=a.output/kind/tag
    folder.mkdir(exist_ok=True,parents=True)
    dest=folder/f'b{block}.json'
    if dest.is_file():
        data=json.loads(dest.read_text())
        for x in data:
            check(x['binary']==sha(a.on if x['depth'] else a.off) and
                  x['log']==sha(a.run/x['path']) and x['core']==a.cpu,'timing identity')
        return data
    target=a.run/'temp'
    target.mkdir(exist_ok=True)
    order=[0,a.depth,a.depth,0] if (block+(CASES if kind=='decode' else ENC).index(item))%2==0 else [a.depth,0,0,a.depth]
    entries=[]
    for j,dep in enumerate(order):
        path=folder/f'b{block}_{j}_d{dep}.log'
        binary=a.on if dep else a.off
        if kind=='decode':
            z=(a.run/('e42/streams' if a.depth==5 else 'verified/archive/d4')/tag)
            meta=json.loads((z/'result.json').read_text())
            stream=(z/'test.bin' if dep else a.inbox/tag/'Current.bin')
            expected=meta['stream'] if dep else (meta['source']['input'] if a.depth==5 else meta['original'])
            check(meta.get('frames',32)==32 and sha(stream)==expected,'stream')
            cmd=[binary,'-b',stream]
        else:
            seq,k=item
            seqcfg=ROOT/'cfg/per-sequence'/f'{seq}.cfg'
            fname=next(s.split(':')[1].strip().split()[0] for s in seqcfg.read_text().splitlines() if s.startswith('InputFile'))
            inp=next(a.video.glob('*/'+fname))
            stream=folder/f'b{block}_{j}_d{dep}.bin'
            cmd=[binary,'-c',ROOT/'cfg/encoder_lowdelay_nx2High.cfg','-c',seqcfg,'-i',inp,'-q','32','-fs',str(k),
                 '-f','4','-b',stream,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o','']
        timing=call(path,cmd)
        body=path.read_text()
        check('TS_FIXED_PREDICTOR=current' in body and 'Total Time:' in body and
              f'compiled={int(dep>0)}' in body and 'E4RD ' not in body and 'E4END ' not in body,'mode')
        if kind=='decode':
            check(body.count('(OK)')==32 and (not dep or f'SPS depth={dep}' in body),'decode MD5')
        else:
            check(f'encoder compiled={int(dep>0)} depth={dep}' in body,'encoder')
            observations(path,4)
        hashes=re.findall(r'\[MD5:([a-f0-9,]+)',body)
        check(len(hashes)==(32 if kind=='decode' else 4),'hashes')
        row=dict(kind=kind,case=tag,block=block,order=j,core=a.cpu,depth=dep,**timing,
                 binary=sha(binary),stream=sha(stream),samples=hashlib.sha256(''.join(hashes).encode()).hexdigest(),
                 path=str(path.relative_to(a.run)),log=sha(path))
        entries.append(row)
        print(time.ctime(),kind,tag,block,j,dep,round(row['cpu'],4),flush=True)
    check(len(set(t['samples'] for t in entries))==1 and all(
        len(set(t['stream'] for t in entries if t['depth']==d))==1 for d in (0,a.depth)),'matching samples')
    for row in entries:
        f=a.run/row['path']
        if kind=='encode':
            testlog=f.with_suffix('.dec.log')
            with testlog.open('w') as handle:
                subprocess.run([a.on.parent/'DecoderApp','-b',f.with_suffix('.bin')],cwd=ROOT,stdout=handle,
                               stderr=subprocess.STDOUT,check=True)
            check(testlog.read_text().count('(OK)')==4,'encode timing decode')
    tmp=dest.with_suffix('.new')
    tmp.write_text(json.dumps(entries,indent=2)+'\n')
    tmp.replace(dest)
    subprocess.run(['sync','-f',dest],check=True)
    return entries

def report(dest,records,kind,depth):
    grouped={}
    for x in records:grouped.setdefault((x['case'],x['block']),[]).append(x)
    rows=[]
    for (s,b),items in grouped.items():
        check([x['depth'] for x in items] in ([0,depth,depth,0],[depth,0,0,depth]),'counterbalance')
        item=dict(case=s,block=b,order=''.join(str(x['depth']) for x in items))
        for k in ('cpu','user','wall'):
            a,t=[sum(x[k] for x in items if x['depth']==d) for d in (0,depth)]
            item.update({k+'0':a,k+str(depth):t,k+'Pct':100*(t/a-1)})
        rows.append(item)
    save(dest/f'{kind}_blocks.csv',rows)
    save(dest/f'{kind}_individual.csv',records)
    cases=sorted(set(z['case'] for z in rows))
    out=[]
    for s in [*cases,'pooled']:
        v=[r for r in rows if r['case']==s or s=='pooled']
        a=sum(row['cpu0'] for row in v)
        t=sum(row['cpu'+str(depth)] for row in v)
        pct=[row['cpuPct'] for row in v]
        item=dict(case=s,blocks=len(v),cpu0=a,**{'cpu'+str(depth):t},cpuPct=100*(t/a-1),medianPct=median(pct),lo=min(pct),hi=max(pct))
        if len(v)>1:
            z=np.array([(row['cpu0'],row['cpu'+str(depth)]) for row in v])
            q=z[np.random.default_rng(2667).integers(0,len(z),size=(10000,len(z)))].sum(1)
            item['resample025'],item['resample975']=np.quantile(100*(q[:,1]/q[:,0]-1),[.025,.975])
        else:item.update(resample025='',resample975='')
        out.append(item)
    save(dest/f'{kind}_timing.csv',out)
    print(out[-1],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--kind',required=True,choices=['encode','decode'])
    p.add_argument('--blocks',type=int)
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--inbox',type=Path,default=DEFAULT)
    p.add_argument('--video',type=Path,default=Path.home()/'videos')
    p.add_argument('--cpu',type=int,default=10)
    p.add_argument('--depth',type=int,choices=[4,5],default=4)
    a=p.parse_args()
    a.output=a.run/('e42/timing' if a.depth==5 else 'timing')
    os.sched_setaffinity(0,{a.cpu})
    app='EncoderApp' if a.kind=='encode' else 'DecoderApp'
    a.on=ROOT/('build/atg_e42-on/bin' if a.depth==5 else 'build/atg_e4-on/bin')/app
    a.off=ROOT/'build/atg_e4-off/bin'/app
    check(a.on.is_file() and a.off.is_file(),'build first')
    records=[]
    for b in range(a.blocks or (2 if a.kind=="encode" else 6)):
        for item in (CASES if a.kind=='decode' else ENC):
            records+=trial(a,a.kind,item,b)
    report(a.output,records,a.kind,a.depth)
