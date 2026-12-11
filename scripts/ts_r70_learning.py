#!/usr/bin/env python3
"""On identical original CABAC input compare continuing the online skip evidence with a restart every 32 pictures."""
import argparse
import json
import math
import os
import subprocess
from collections import defaultdict
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r61_reference import build
from ts_r62_zero import instrument as gates

B=32768


def instrument(name,src):
    defines=''.join(f'#define {s} 1\n' for s in ('TS_R63','TS_R65','TS_R68','TS_R69_DIRECT','TS_R70','TS_R62_FROZEN'))
    return defines+gates(name,src)


def ideal(records,end,restarted):
    banks=defaultdict(lambda:[0]*7)
    for r in records:
        if r['poc']>=end:continue
        key=(r['epoch'],r['poc']//32 if restarted else 0,r['band'],r['area'])
        for j in range(1,7):banks[key][j]+=r[f'd{j}']
    objective=0.;best=0.
    for bank in banks.values():
        top=max(bank);normal=sum(2**((v-top)/B) for v in bank)
        objective+=math.log2(7)-top/B-math.log2(normal);best-=top/B
    if objective<best-1e-7 or objective>best+len(banks)*math.log2(7)+1e-7:raise ValueError('implausible mixture regret')
    return objective,best,len(banks)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r69/wire');p.add_argument('--gate',type=Path,default=ROOT/'docs/experiments/results/r62_zero/development')
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    model=json.loads((a.gate/'frozen.json').read_text());table=a.gate/'table.txt'
    if model['table']!=sha(table):raise ValueError('unfrozen zero gate')
    if not (w/'DecoderApp').exists():build(a.build.resolve(),w,instrument)
    allrows=[];points=[];ids=[]
    for n in a.names:
        m,ref=read_arm(folder(n),'reference');frames=int(m['signature']['frames']);d=w/n;d.mkdir(exist_ok=True);log=d/'decode.log'
        old=a.wire/n/'trace.log';base=ref/'stream.bin'
        if sha(a.wire/n/'wire_m0.bin')!=sha(base):raise ValueError('mismatched untreated bitstream')
        env=dict(os.environ,HHI_R62_TABLE=str(table.resolve()))
        with log.open('w') as dst:
            rr=subprocess.run([str(w/'DecoderApp'),'-b',str(base)],env=env,stdout=dst,stderr=subprocess.PIPE,text=True,check=True)
        md,rd=check_log(ref/'encode.log',frames,False,False)
        if md!=check_log(log,frames,True,True)[0]:raise ValueError('anchor changed while estimating learned-history effect')
        warm={}
        for line in old.read_text().splitlines():
            if line.startswith('R68_P '):
                i,k,g,num,b,raw,reference,_,fine,_,outcome,_,_=map(int,line.split()[1:])
                warm[i,k,g]=num,b,raw,reference,fine,outcome
        data=[];seen=set();resets=[int(s.split()[1]) for s in rr.stderr.splitlines() if s.startswith('R65_RESET ')]
        for line in rr.stderr.splitlines():
            if not line.startswith('R70_P '):continue
            v=list(map(int,line.split()[1:]));i,k,g,num,b,raw,refprice,fine,protected,cold,guard,changed=v[:12]
            if (i,k,g) in seen or warm[i,k,g]!=(num,b,raw,refprice,fine,protected):raise ValueError('frozen implementation and wire have different native prices')
            seen.add((i,k,g));scores=v[12:18]
            if i<32 and (changed or fine!=cold or protected!=guard):raise ValueError('identical startup does not coincide')
            data.append(dict(name=n,epoch=max(t for t in resets if t<=i),poc=i,band=k,area=g,events=num,ones=b,native=raw,reference=refprice,
                  fine=fine,protected=protected,cold_fine=cold,cold_protected=guard,changed=changed,**{f'd{j+1}':v for j,v in enumerate(scores)}))
        if seen!=warm.keys():raise ValueError('missing real comparison')
        allrows+=data
        for start,end in [(0,min(32,frames))]+([(32,frames),(0,frames)] if frames>32 else []):
            sel=[v for v in data if start<=v['poc']<end];bits=sum(int(rd[i][0]) for i in range(start,end));raw=sum(v['native'] for v in sel)
            warm_ideal=ideal(data,end,False)[0]-ideal(data,start,False)[0];cold_ideal=ideal(data,end,True)[0]-ideal(data,start,True)[0]
            rel={k:(sum(v[k] for v in sel)-raw)/B for k in ('reference','fine','protected','cold_fine','cold_protected')}
            diff=rel['protected']-rel['cold_protected']
            points.append(dict(name=n,first=start,end=end,anchor_bits=bits,skip_events=sum(v['events'] for v in sel),changed_skip=sum(v['changed'] for v in sel),
                **{k+'_bits':v for k,v in rel.items()},ideal_fine=warm_ideal,ideal_cold_fine=cold_ideal,rounded_warm_vs_ideal=rel['fine']-warm_ideal,
                rounded_cold_vs_ideal=rel['cold_fine']-cold_ideal,carried_minus_restarted_bits=diff,carried_minus_restarted_pct=100*diff/bits))
        ids.append(dict(name=n,anchor=sha(base),production_stream=sha(a.wire/n/'wire_m28.bin'),actual_gates=sha(old),shadow=sha(w/'DecoderApp'),
                        raw_trace=__import__('hashlib').sha256(rr.stderr.encode()).hexdigest(),unchanged_md5=frames))
    write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',allrows);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
