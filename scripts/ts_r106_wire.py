#!/usr/bin/env python3
"""Replay R104 and R106 with native R102 decisions, verify every C++ causal state and keep actual byte charges."""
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
from ts_r85_point import load,verify
from ts_r85_verify import paired
from ts_r85_fit import PRICE
from ts_r85_mirror import assemble
from ts_r99_prefix import M
from ts_r103_probe import FIXED
from ts_r104_overlap import robust,project
from ts_r105_sequential import split
from ts_r106_build import WORK,BASE,OVERLAP

PRIOR=20099659687796


def expected(name):
    _,source,sig,md,rd=paired(name,'reference')
    meta,folder=verify(FIXED/'v102'/name)
    src,dir103=verify(BASE/'traces'/name)
    if (src['inputs']['target']!=sha(folder.parent/'ok.json') or
        meta['inputs']['reference_receipt']!=sha(source.parent/'ok.json')):
        raise ValueError('different fixed replay')
    ctrl=load(OVERLAP/'model.json')
    centres={(g,n):v for g,n,v in ctrl['centres']}
    with (folder/'pictures.csv').open() as fp:
        sizes={int(r['poc']):[int(r['base_bits'])+int(r['total'])] for r in csv.DictReader(fp)}
    layers={int(line.split()[1]):int(line.split('TId:')[1].split()[0])
        for line in (source/'encode.log').read_text().splitlines() if line.startswith('POC ')}
    if list(sizes)!=list(rd) or list(layers)!=list(rd):
        raise ValueError('changed POC order')
    packet=dict(split(name))
    bank={}
    header=[];values=[[],[]]
    for poc,tid in layers.items():
        if not poc:continue
        key=((poc-1)//32,tid)
        u,v=bank.get(key,(0,0))
        k=(2*M*u+PRIOR+v)//(2*(PRIOR+v))
        header.append((poc,tid,u,v,k))
        for a,l,r,n,j,b,g,z,c,*_ in packet.get(poc,[]):
            s0=robust(l,r,n,centres[g,n]) if (g,n) in centres else 0
            for branch,(s,gain) in enumerate(((s0,ctrl['k']),(z-c,k))):
                q=project(j,s,gain)
                values[branch].append((poc,tid,s,gain,j,b,q))
            p=2*j+1
            u+=(z-c)*(b*1024-p)
            v+=(z-c)**2*p*(1024-p)
        bank[key]=u,v
    return folder/'stream.bin',sizes,md,header,values


def audit(name,branch,reference,work):
    stream,rates,md,heads,variants=reference
    wanted=variants[branch]
    exe=work/'mirror/DecoderApp'
    if load(exe.parent/'identity.json')[str(exe)]!=sha(exe):
        raise ValueError('observer identity')
    dest=work/f'wire{104+2*branch}'/name
    dest.mkdir(exist_ok=True,parents=True)
    inputs=dict(mirror=sha(exe),r102=sha(stream.parent.parent/'ok.json'),branch=branch,
      r103=sha(BASE/'traces'/name/'ok.json'),build=sha(exe.parent/'build.json'))
    if not (dest/'ok.json').is_file():
        out=Path(tempfile.mkdtemp(prefix='trial_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            area=Path(tmp)
            with (out/'decode.log').open('xb') as fp,(area/'trace.log').open('xb') as err:
                subprocess.run([str(exe),'-b',str(stream)],cwd=ROOT,timeout=240,
                    stdout=fp,stderr=err,env=dict(env,TS_WIRE_DIR=tmp,HHI_R106_BRANCH=str(branch)),check=True)
            if check_log(out/'decode.log',len(md),True,True)[0]!=md:raise ValueError('trajectory changed')
            text=(area/'trace.log').read_text().splitlines()
            filtered=''.join(t+'\n' for t in text if t.startswith(('R106_P ','R106_B ')))
            charge=sum((1 if r[1]==28 else -1)*r[5] for r in (list(map(int,t.split()[1:]))
                       for t in text if t.startswith('R78_P ')))
            payload,packets=assemble(stream,area,rates,version=None)
            if 8*(len(payload)-stream.stat().st_size)!=sum(x['total'] for x in packets):
                raise ValueError('wire accounting')
            if charge!=sum(PRICE[q][b]-PRICE[j][b] for _,_,_,_,j,b,q in wanted):
                raise ValueError('different priced stream')
            def extract(label):
                return [tuple(map(int,x.split()[1:])) for x in filtered.splitlines() if x.startswith(label)]
            if extract('R106_P ')!=heads or extract('R106_B ')!=wanted:raise ValueError('C++ state mismatch')
            (out/'states.gz').write_bytes(gzip.compress(filtered.encode(),mtime=0))
            write_csv(out/'pictures.csv',packets)
        files=[out/k for k in ('pictures.csv','states.gz','decode.log')]
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,charge=charge,
              outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    m,path=verify(dest)
    if m['inputs']!=inputs:raise ValueError('different input')
    records=gzip.decompress((path/'states.gz').read_bytes()).decode().splitlines()
    if ([tuple(map(int,x.split()[1:])) for x in records if x.startswith('R106_P ')]!=heads or
        [tuple(map(int,x.split()[1:])) for x in records if x.startswith('R106_B ')]!=wanted):
        raise ValueError('damaged evidence')
    with (path/'pictures.csv').open() as fp:
        seq=list(csv.DictReader(fp))
    row=dict(name=name,method=104+2*branch,frames=len(md),events=len(wanted),
             delta_q15=m['charge'],**{k:sum(int(r[k]) for r in seq) for k in ('renorm','flush','escape','total')},
             receipt=sha(dest/'ok.json'))
    print(name,row['method'],round(m['charge']/32768,2),row['total'],flush=True)
    return row


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    work=a.work.resolve()
    if any(sha(Path(k))!=v for k,v in load(work/'mirror/build.json').items()):raise ValueError('sources changed')
    if len(a.names)!=len(set(a.names)):p.error('duplicates')
    rows=[]
    for n in a.names:
        reference=expected(n)
        rows.extend(audit(n,b,reference,work) for b in (0,1))
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'prices.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(observer=sha(work/'mirror/DecoderApp'),prior=PRIOR,
        scope='fixed R102 header counterfactual only, states recomputed and every C++ offer verified'),indent=2)+'\n')
