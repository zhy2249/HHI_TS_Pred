#!/usr/bin/env python3
"""Test the exact decoder-visible native rank bounds on fixed 33/65-frame R100 streams."""
import argparse
from collections import Counter
import csv
import gzip
import json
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
from ts_r85_point import load,verify
from ts_r85_verify import paired
from ts_r99_prefix import records
from ts_r107_phase import BASE
from ts_r108_build import WORK


def counts(data,mass,low=None):
    stats=Counter(groups=0,positions=0,gt1=0,actual_high=0,certain=0,ambiguous=0,changed=0,
                  wins=0,losses=0,nominal_q15=0,delta_q15=0,up=0,down=0)
    observed=[Counter(bins=0,ones=0,prediction=0,original=0,price=0,large=0) for _ in range(3)]
    u,v=mass
    for i,idx,l,t,left,top,x,rank,s,b,par,post,j,q,lw,bits,d in records(data):
        stats['groups']+=i==0
        stats['positions']+=1
        if not x:
            if rank or b or post or d:raise ValueError('zero level mismatch')
            continue
        p=2*j+1
        a=max(left,top)
        actual=1 if x==a else x+int(x<a)
        if (actual!=rank or b!=(rank>1) or par!=(rank%2 if b else 0) or
            (s==0 and a>=2) or (s==2 and a<2) or (post==0 and x>=2) or (post==2 and x<2)):
            raise ValueError('rank mismatch')
        expected=512*p*u//(p*u+(1024-p)*v) if s==2 and u>v else j
        if low is not None and not s and a and low[0]<low[1]:
            expected=512*p*low[0]//(p*low[0]+(1024-p)*low[1])
        if q!=expected or d!=PRICE[q][b]-PRICE[j][b]:
            raise ValueError('row or charge mismatch')
        if s==2:stats['up' if b else 'down']+=1024-p if b else p
        observed[s].update(bins=1,ones=b,prediction=p,original=PRICE[j][b],price=d,large=a>=2)
        stats.update(gt1=1,actual_high=a>=2,certain=s==2,ambiguous=s==1,changed=j!=q,
                     wins=d<0,losses=d>0,nominal_q15=PRICE[j][b],delta_q15=d)
    return dict(stats),[dict(state=s,**tab) for s,tab in enumerate(observed)]


def reader(name,mass,work,low=None):
    ref,cur,sig,pics,rd=paired(name,'reference')
    fixed,src=verify(BASE/'v100'/name)
    if (fixed['inputs']['version']!=100 or fixed['inputs']['source']!=ref['outputs']['stream.bin'] or
        fixed['inputs']['reference_receipt']!=sha(cur.parent/'ok.json')):
        raise ValueError('R100 reference changed')
    with (src/'pictures.csv').open() as fp:
        rate={int(t['poc']):[int(t['base_bits'])+int(t['total'])] for t in csv.DictReader(fp)}
    if list(rate)!=list(rd):raise ValueError('wrong POC order')
    stream=src/'stream.bin'
    exe=work/'mirror/DecoderApp'
    if load(exe.parent/'identity.json')[str(exe)]!=sha(exe):raise ValueError('observer changed')
    suffix='' if low is None else f'_low_{low[0]}_{low[1]}'
    dest=work/(f'fit_{mass[0]}_{mass[1]}'+suffix)/name
    dest.mkdir(exist_ok=True,parents=True)
    inputs=dict(encoder=sha(cur.parent/'ok.json'),r100=sha(src.parent/'ok.json'),model=list(mass),
                build=sha(exe.parent/'build.json'),exe=sha(exe))
    if low is not None:inputs['low']=list(low)
    if not (dest/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='trace_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        if low is not None:env.update(HHI_R109_UP=str(low[0]),HHI_R109_DOWN=str(low[1]))
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            area=Path(tmp)
            with (out/'decoder.log').open('xb') as f,(area/'trace.log').open('xb') as err:
                res=subprocess.run([str(exe),'-b',str(stream)],cwd=ROOT,stdout=f,stderr=err,timeout=300,
                  env=dict(env,TS_WIRE_DIR=tmp,HHI_R108_UP=str(mass[0]),HHI_R108_DOWN=str(mass[1])))
            if res.returncode:
                publish_text(out/'failed.txt',(area/'trace.log').read_text(errors='replace')[-1600:])
                raise ValueError(f'decoder exit {res.returncode} {out}')
            if check_log(out/'decoder.log',len(rd),True,True)[0]!=pics:raise ValueError('decoder differs')
            lines=(area/'trace.log').read_text().splitlines()
            data=''.join(r[5:]+'\n' for r in lines if r.startswith('R108 '))
            totals,_=counts(data,mass,low)
            charges=sum((1 if t[1]==28 else -1)*t[5] for t in (list(map(int,r.split()[1:]))
                        for r in lines if r.startswith('R78_P ')))
            if totals['delta_q15']!=charges:raise ValueError('native prices disagree')
            blob,details=assemble(stream,area,rate,version=None)
            fee={key:sum(t[key] for t in details) for key in ('renorm','flush','escape','total')}
            unchanged=mass[0]<=mass[1] and (low is None or low[0]>=low[1])
            if 8*(len(blob)-stream.stat().st_size)!=fee['total'] or (unchanged and blob!=stream.read_bytes()):
                raise ValueError('arithmetic emission mismatch')
            (out/'bins.gz').write_bytes(gzip.compress(data.encode(),mtime=0))
            write_csv(out/'pictures.csv',details)
        files=[out/k for k in ('decoder.log','bins.gz','pictures.csv')]
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,stats=totals,fee=fee,
            outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    record,path=verify(dest)
    payload=gzip.decompress((path/'bins.gz').read_bytes()).decode()
    totals,states=counts(payload,mass,low)
    if record['inputs']!=inputs or record['stats']!=totals:raise ValueError('changed inputs')
    row=dict(name=name,training=int(name in TRAIN),frames=len(rd),anchor_bits=ref['vcl_log_bits'],
             **totals,**record['fee'],receipt=sha(dest/'ok.json'))
    print(name,mass,totals['gt1'],totals['certain'],round(totals['delta_q15']/32768,3),row['total'],flush=True)
    return row,states,payload


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    work=a.work.resolve()
    if any(sha(Path(x))!=v for x,v in load(work/'mirror/build.json').items()):raise ValueError('different code')
    dev=[reader(n,[512,512],work)[0] for n in TRAIN]
    mass=[512+sum(t[term] for t in dev) for term in ('up','down')]
    rows=[];by_state=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        f=Path(tmp)/'proof'
        with f.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(1,*mass,file=fp)
            for n in dict.fromkeys([*TRAIN,*a.names]):
                rec,groups,text=reader(n,mass,work)
                rows.append(rec)
                by_state.extend(dict(name=n,**r) for r in groups)
                print(2,int(n in TRAIN),file=fp)
                fp.write(text)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckRankBounds.lean',str(f)],
                                       cwd=ROOT/'lean',text=True).strip()
        g,n,k,d=[sum(v[t] for v in rows) for t in ('groups','positions','certain','delta_q15')]
        if checked!=f'groups={g} positions={n} eligible={k} delta_q15={d}':raise ValueError(checked)
        proof=sha(f)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    write_csv(a.out/'states.csv',by_state)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,source=[v['receipt'] for v in dev],
        mass=mass,check=checked,witness=proof,checker=sha(ROOT/'lean/CheckRankBounds.lean'),
        observer=sha(work/'mirror/DecoderApp'),scope='non-BDPCM TS rank, fixed R100 header diagnostic, no new syntax'),
        indent=2)+'\n')
    print(checked)
