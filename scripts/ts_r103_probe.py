#!/usr/bin/env python3
"""Quantify conditional density on R102 skip rows and price the identical bins in a second CABAC state."""
import argparse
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
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r85_mirror import assemble
from ts_r99_prefix import records
from ts_r103_model import WORK,TRAIN,PRICE,terms,M,EDGE,training

FIXED=ROOT/'runs/ts_r102/fixed'


def audit(name,model,work):
    ref,cur,sig,pics,rd=paired(name,'reference')
    m,src=verify(FIXED/'v102'/name)
    if (m['inputs']['reference_receipt']!=sha(cur.parent/'ok.json') or m['inputs']['version']!=102 or
        m['inputs']['source']!=ref['outputs']['stream.bin']):
        raise ValueError('unverified R102 input')
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:raise ValueError('unregistered mirror')
    stream=src/'stream.bin'
    with (src/'pictures.csv').open() as fp:
        rates={int(row['poc']):[int(row['base_bits'])+int(row['total'])] for row in csv.DictReader(fp)}
    if list(rd)!=list(rates):raise ValueError('picture order mismatch')
    inputs=dict(exe=sha(exe),build=sha(exe.parent/'build.json'),model=sha(work/'model.json'),target=sha(src.parent/'ok.json'))
    dest=work/'traces'/name
    dest.mkdir(exist_ok=True,parents=True)
    if not (dest/'ok.json').is_file():
        out=Path(tempfile.mkdtemp(dir=dest,prefix='trial_'))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            folder=Path(tmp)
            with (out/'decode.log').open('xb') as log,(folder/'trace.log').open('xb') as trace:
                subprocess.run([str(exe),'-b',str(stream)],stdout=log,stderr=trace,env=dict(env,TS_WIRE_DIR=tmp),
                               cwd=ROOT,timeout=300,check=True)
            if check_log(out/'decode.log',len(rd),True,True)[0]!=pics:raise ValueError('pixel mismatch')
            lines=(folder/'trace.log').read_text().splitlines()
            payload=''.join(line[5:]+'\n' for line in lines if line.startswith('R103 '))
            delta=sum((1 if t[1]==28 else -1)*t[5] for t in (list(map(int,row.split()[1:])) for row in lines if row.startswith('R78_P ')))
            if delta!=sum(r[-1] for r in records(payload)):raise ValueError('different arithmetic charge')
            blob,pictures=assemble(stream,folder,rates,version=None)
            costs={k:sum(p[k] for p in pictures) for k in ('renorm','flush','escape','total')}
            if costs['total']!=8*(len(blob)-stream.stat().st_size):raise ValueError('size mismatch')
            (out/'events.gz').write_bytes(gzip.compress(payload.encode(),mtime=0))
            write_csv(out/'pictures.csv',pictures)
        files=[out/f for f in ('decode.log','events.gz','pictures.csv')]
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,costs=costs,
                 outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    rec,folder=verify(dest)
    if rec['inputs']!=inputs:raise ValueError('changed source')
    payload=gzip.decompress((folder/'events.gz').read_bytes()).decode()
    rows=list(records(payload))
    if name in TRAIN:
        orig=list(training(name,load(EDGE/'model/identity.json')['masses'][-1]))
        if [v[:6] for v in rows]!=orig:raise ValueError('differing R86 and R102 skip observations')
    centres={(g,n):c for g,n,c in model['centres']}
    event_count=coverage=changed=base=u=v=charge=errors=0
    for a,l,r,n,j,b,g,z,c,q,paid in rows:
        idx,normalized=terms(a,l,r,n)
        if (g,n)!=idx or normalized!=z or centres.get(idx,z)!=c:raise ValueError('incorrect predictor')
        s=z-c
        p=2*j+1
        event_count+=1
        coverage+=s!=0
        changed+=q!=j
        errors+=idx not in centres and g!=0
        base+=PRICE[j][b]
        u+=s*(1024*b-p)
        v+=s*s*p*(1024-p)
        charge+=paid
    out=dict(name=name,training=int(name in TRAIN),anchor_bits=ref['vcl_log_bits'],events=event_count,coverage=coverage,
             changed=changed,no_centre=errors,base_q15=base,delta_q15=charge,u=u,v=v,**rec['costs'],receipt=sha(dest/'ok.json'))
    print(name,event_count,changed,round(charge/32768,3),out['total'],flush=True)
    return out,payload


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    work=a.work.resolve()
    if any(sha(Path(k))!=v for k,v in load(work/'mirror/build.json').items()):raise ValueError('changed build')
    model=load(work/'model.json')
    if tuple(model['training'])!=TRAIN:raise ValueError('training identity')
    rows=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        proof=Path(tmp)/'proof'
        with proof.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(1,model['k'],file=fp)
            for g,n,c in model['centres']:print(2,g,n,c,file=fp)
            for name in dict.fromkeys([*TRAIN,*a.names]):
                row,data=audit(name,model,work)
                print(3,row['training'],file=fp)
                fp.write(data)
                rows.append(row)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckSupportDensity.lean',str(proof)],
                                         cwd=ROOT/'lean',text=True).strip()
        target=dict(events=sum(r['events'] for r in rows),u=model['u'],v=model['v'],k=model['k'],delta_q15=sum(r['delta_q15'] for r in rows))
        if checked!=' '.join(f'{k}={v}' for k,v in target.items()):raise ValueError(checked)
        witness=sha(proof)
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/'prices.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(model=model,lean=checked,witness=witness,
        checker=sha(ROOT/'lean/CheckSupportDensity.lean'),observer=sha(work/'mirror/DecoderApp'),
        scope='R102 reference header with unchanged prior updates, skip density diagnostic'),indent=2)+'\n')
    print(checked)
