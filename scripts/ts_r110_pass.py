#!/usr/bin/env python3
"""Replay capped native magnitudes from pass 2 and measure an ordered correction of its first greater flag."""
import argparse
import csv
from collections import Counter,defaultdict
import gzip
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE,TRAIN
from ts_r85_mirror import assemble
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r87_pool import fit,project
from ts_r99_prefix import records
from ts_r110_build import WORK

FIXED=ROOT/'runs/ts_r109/fixed'


def hist(data):
    counts=defaultdict(lambda:[0,0])
    for entry in records(data):
        if entry[9]:counts[0,10-entry[7],entry[15]][entry[10]&1]+=1
    return counts


def table(model):
    return [[j if not model else project(model['pools'][9-p],j) for j in range(512)] for p in range(10)]


def rates(name,rows,mapping):
    totals=Counter(groups=0,positions=0,active=0,high=0,changed=0,base=0,delta=0,good=0,bad=0,saturated=0)
    by_state=[Counter(events=0,ones=0,expectation=0,price=0,post=0,odd=0) for _ in range(10)]
    for entry in records(rows):
        i,slot,left,top,l,t,x,p,first,n,flags,after,out,budget,lw,j,q=entry
        a=max(l,t)
        r=0 if not x else 1 if a==x else x+int(x<a)
        if (p!=min(9,a) or out!=min(9,x) or after!=(r if r<10 else 10+r%2)
            or n!=min(4,r//2) or flags!=(1<<min(4,max(0,(r-2)//2)))-1):
            raise ValueError('native rank mismatch')
        totals.update(positions=1,groups=i==0,saturated=r>=10)
        if not n:continue
        bit=flags&1
        if q!=mapping[p][j]:raise ValueError('table mismatch')
        cost=PRICE[q][bit]-PRICE[j][bit]
        totals.update(active=1,high=p>=4,changed=q!=j,base=PRICE[j][bit],delta=cost,good=cost<0,bad=cost>0)
        by_state[p].update(events=1,ones=bit,expectation=2*j+1,price=cost,post=2*q+1,odd=first==3)
    return dict(totals),[dict(name=name,predictor=k,**c) for k,c in enumerate(by_state)]


def measure(name,model,work):
    ref,cur,sig,pics,rd=paired(name,'reference')
    m,base=verify(FIXED/'v109'/name)
    if (m['inputs']['version']!=109 or m['inputs']['reference_receipt']!=sha(cur.parent/'ok.json')
        or m['inputs']['source']!=ref['outputs']['stream.bin']):raise ValueError('different source')
    with (base/'pictures.csv').open() as fp:
        bits={int(r['poc']):[int(r['base_bits'])+int(r['total'])] for r in csv.DictReader(fp)}
    if list(bits)!=list(rd):raise ValueError('wrong coded order')
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:raise ValueError('changed reader')
    stream=base/'stream.bin'
    mapping=table(model)
    dest=work/('ordered' if model else 'raw')/name
    dest.mkdir(exist_ok=True,parents=True)
    inputs=dict(program=sha(exe),origin=sha(base.parent/'ok.json'),model=model,source=sha(exe.parent/'build.json'))
    if not (dest/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='trial_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            area=Path(tmp);tab=area/'table'
            tab.write_text(''.join(' '.join(map(str,line))+'\n' for line in mapping))
            with (out/'decode.log').open('xb') as fp,(area/'trace.log').open('xb') as err:
                proc=subprocess.run([str(exe),'-b',str(stream)],stdout=fp,stderr=err,cwd=ROOT,timeout=300,
                      env=dict(env,TS_WIRE_DIR=tmp,HHI_R110_ROWS=str(tab)))
            if proc.returncode:
                publish_text(out/'failed.txt',(area/'trace.log').read_text(errors='replace')[-1500:])
                raise ValueError(f'R110 failed in {out}')
            if check_log(out/'decode.log',len(rd),True,True)[0]!=pics:raise ValueError('reconstruction mismatch')
            lines=(area/'trace.log').read_text().splitlines()
            payload=''.join(line[5:]+'\n' for line in lines if line.startswith('R110 '))
            totals,_=rates(name,payload,mapping)
            charge=sum((1 if z[1]==28 else -1)*z[5] for z in (list(map(int,t.split()[1:]))
                for t in lines if t.startswith('R78_P ')))
            if charge!=totals['delta']:raise ValueError('fractional mismatch')
            blob,pictures=assemble(stream,area,bits,version=None)
            delta={k:sum(t[k] for t in pictures) for k in ('renorm','flush','escape','total')}
            if delta['total']!=8*(len(blob)-stream.stat().st_size) or (model is None and blob!=stream.read_bytes()):
                raise ValueError('arithmetic mismatch')
            (out/'events.gz').write_bytes(gzip.compress(payload.encode(),mtime=0))
            write_csv(out/'pictures.csv',pictures)
        files=[out/k for k in ('events.gz','decode.log','pictures.csv')]
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,stats=totals,fee=delta,
            outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    rec,folder=verify(dest)
    data=gzip.decompress((folder/'events.gz').read_bytes()).decode()
    totals,states=rates(name,data,mapping)
    if rec['inputs']!=inputs or rec['stats']!=totals:raise ValueError('stored state mismatch')
    row=dict(name=name,training=int(name in TRAIN),frames=len(pics),anchor_bits=ref['vcl_log_bits'],
             **totals,**rec['fee'],receipt=sha(dest/'ok.json'))
    print(name,row['positions'],row['active'],round(row['delta']/32768,3),row['total'],flush=True)
    return row,states,data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    opt=p.parse_args()
    work=opt.work.resolve()
    if any(sha(Path(f))!=v for f,v in load(work/'mirror/build.json').items()):raise ValueError('build mismatch')
    dev={n:measure(n,None,work) for n in TRAIN}
    model=fit([hist(data) for _,_,data in dev.values()],0,10)
    rows=[];states=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        proof=Path(tmp)/'proof'
        with proof.open('x') as fp:
            den=math.lcm(*(u+v for u,v in model['pools']))
            print(0,den,file=fp)
            for (a,b),(u,v) in zip(model['masses'],model['pools'],strict=True):
                print(1,a,b,den*u//(u+v),u,v,file=fp)
            for x,y in PRICE:print(2,x,y,file=fp)
            for name in dict.fromkeys([*TRAIN,*opt.names]):
                row,cells,data=measure(name,model,work)
                if name in dev and hist(dev[name][2])!=hist(data):raise ValueError('observations changed')
                rows.append(row);states.extend(cells)
                print(3,row['training'],file=fp)
                for line in data.splitlines():print(4,line,file=fp)
        verified=subprocess.check_output(['lake','env','lean','--run','CheckPassTwoRank.lean',str(proof)],
                            cwd=ROOT/'lean',text=True).strip()
        g,n,h,d=[sum(x[k] for x in rows) for k in ('groups','positions','active','delta')]
        if verified!=f'groups={g} positions={n} active={h} delta_q15={d}':raise ValueError(verified)
        digest=sha(proof)
    opt.out.mkdir(exist_ok=True,parents=True)
    write_csv(opt.out/'points.csv',rows)
    write_csv(opt.out/'states.csv',states)
    publish_text(opt.out/'identity.json',json.dumps(dict(training=TRAIN,control=[v[0]['receipt'] for v in dev.values()],
        model=model,verified=verified,witness=digest,checker=sha(ROOT/'lean/CheckPassTwoRank.lean'),
        observer=sha(work/'mirror/DecoderApp'),scope='completed regular TS pass 2 positions, fixed R109 header only'),
        indent=2)+'\n')
    print(verified)


if __name__=='__main__':main()
