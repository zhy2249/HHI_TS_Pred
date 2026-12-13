#!/usr/bin/env python3
"""TS post-hit innovation pricing. Learn on the two frozen windows and replay once per new trajectory."""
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
from ts_r85_fit import TRAIN,PRICE
from ts_r85_mirror import assemble
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r96_fixed import WORK as FIXED
from ts_r99_build import WORK

M=1<<32


def fit(stats):
    u=sum(r['u'] for r in stats)
    v=sum(r['v'] for r in stats)
    if v<=0:raise ValueError('degenerate training set')
    k=(2*M*u+v)//(2*v)
    if not (abs(k)<=1<<30 and v*(2*k-1)<=2*M*u<=v*(2*k+1)):
        raise ValueError('out of range')
    return u,v,k


def records(text):
    for line in text.splitlines():
        yield tuple(map(int,line.split()))


def evaluate(payload,k,stopped=False):
    c=Counter(groups=0,events=0,eligible=0,changed=0,clipped=0,wins=0,losses=0,
               base_q15=0,eligible_q15=0,delta_q15=0,u=0,v=0)
    pos=hits=score=0
    for i,h,s,j,b,q,price in records(payload):
        if not i:
            pos=hits=score=0
            c['groups']+=1
        if not (pos==i<16 and 0<=j<512 and 0<=b<=1 and hits==h and score==s):
            raise ValueError('native progression')
        p=2*j+1
        r=b*1024-p
        variance=p*(1024-p)
        c['events']+=1
        c['base_q15']+=PRICE[j][b]
        if h:
            c['eligible']+=1
            c['eligible_q15']+=PRICE[j][b]
            c['u']+=s*r
            c['v']+=s*s*variance
        z=k*s*variance if h else 0
        d=((abs(z)+M)//(2*M))*(-1 if z<0 else 1)
        if q!=max(0,min(511,j+d)) or price!=PRICE[q][b]-PRICE[j][b]:
            raise ValueError('projected row or price mismatch')
        c['clipped']+=q!=j+d
        c['wins']+=price<0
        c['losses']+=price>0
        c['changed']+=q!=j
        c['delta_q15']+=price
        pos+=1
        hits+=b
        if not stopped or not h:
            score+=r
    if not c['events']:raise ValueError('no explicit events')
    return dict(c)


def measure(name,k,work,stopped=False):
    source,cur,sig,pics,rd=paired(name,'reference')
    fixed,folder=verify(FIXED/'v92'/name)
    if (fixed['inputs']['source']!=source['outputs']['stream.bin'] or fixed['inputs']['version']!=92 or
            fixed['inputs']['reference_receipt']!=sha(cur.parent/'ok.json')):
        raise ValueError('different source')
    with (folder/'pictures.csv').open() as fp:
        rates={int(row['poc']):[int(row['base_bits'])+int(row['total'])] for row in csv.DictReader(fp)}
    if list(rates)!=list(rd):raise ValueError('changed coded order')
    stream=folder/'stream.bin'
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('observer changed')
    dest=work/f'k{k}'/name
    dest.mkdir(parents=True,exist_ok=True)
    inputs=dict(k=k,fixed=sha(folder.parent/'ok.json'),mirror=sha(exe),recipe=sha(exe.parent/'build.json'))
    if stopped:inputs['stop_at_first']=True
    if not (dest/'ok.json').is_file():
        path=Path(tempfile.mkdtemp(prefix='trial_',dir=dest))
        env={key:v for key,v in os.environ.items() if not key.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        with tempfile.TemporaryDirectory(dir=path) as tmp:
            area=Path(tmp)
            with (path/'decoder.log').open('xb') as fp,(area/'trace.log').open('xb') as err:
                subprocess.run([str(exe),'-b',str(stream)],cwd=ROOT,timeout=300,
                    env=dict(env,HHI_R99_K=str(k),TS_WIRE_DIR=str(area)),stdout=fp,stderr=err,check=True)
            if check_log(path/'decoder.log',sig['frames'],True,True)[0]!=pics:
                raise ValueError('observer changed R92')
            trace=(area/'trace.log').read_text().splitlines()
            payload=''.join(z[4:]+'\n' for z in trace if z.startswith('R99 '))
            data=evaluate(payload,k,stopped)
            tally=sum((1 if v[1]==28 else -1)*v[5] for v in (list(map(int,t.split()[1:]))
                      for t in trace if t.startswith('R78_P ')))
            blob,units=assemble(stream,area,rates,version=None)
            delta={v:sum(t[v] for t in units) for v in ('interval_q15','renorm','flush','escape','total')}
            if tally!=data['delta_q15'] or delta['total']!=8*(len(blob)-stream.stat().st_size) or (k==0 and blob!=stream.read_bytes()):
                raise ValueError('diagnostic differs from measured rates')
            (path/'rows.gz').write_bytes(gzip.compress(payload.encode(),mtime=0))
            write_csv(path/'pictures.csv',units)
        files=[path/n for n in ('decoder.log','pictures.csv','rows.gz')]
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=path.name,arithmetic=delta,statistics=data,
                     outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    meta,path=verify(dest)
    payload=gzip.decompress((path/'rows.gz').read_bytes()).decode()
    data=evaluate(payload,k,stopped)
    if inputs!=meta['inputs'] or data!=meta['statistics']:raise ValueError('old experiment identity conflict')
    row=dict(name=name,training=int(name in TRAIN),frames=len(pics),anchor_bits=source['vcl_log_bits'],k=k,
             **data,**meta['arithmetic'],receipt=sha(dest/'ok.json'))
    print(name,k,row['eligible'],round(row['delta_q15']/32768,3),row['total'],flush=True)
    return row,payload


def run(names,work,out,stopped=False):
    if any(sha(Path(k))!=v for k,v in load(work/'mirror/build.json').items()):
        raise ValueError('observer source mismatch')
    base={n:measure(n,0,work,stopped)[0] for n in TRAIN}
    u,v,k=fit(list(base.values()))
    rows=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        proof=Path(tmp)/'proof'
        with proof.open('x') as fp:
            for x,y in PRICE: print(0,x,y,file=fp)
            if stopped:print(1,k,100,file=fp)
            else:print(1,k,file=fp)
            for n in dict.fromkeys([*TRAIN,*names]):
                row,payload=measure(n,k,work,stopped)
                print(2,int(n in TRAIN),file=fp)
                fp.write(payload)
                rows.append(row)
                if n in base and any(row[x]!=base[n][x] for x in ('u','v','events','eligible','base_q15')):
                    raise ValueError('intervention fed into the observations')
        status=subprocess.check_output(['lake','env','lean','--run','CheckPrefixInnovation.lean',str(proof)],
                                       cwd=ROOT/'lean',text=True).strip()
        g,t,delta=[sum(row[x] for row in rows) for x in ('groups','events','delta_q15')]
        if status!=f'groups={g} events={t} u={u} v={v} k={k} delta_q15={delta}':
            raise ValueError(status)
        stamp=sha(proof)
        print(status,flush=True)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'prices.csv',rows)
    publish_text(out/'identity.json',json.dumps(dict(training=TRAIN,training_zero=[r['receipt'] for r in base.values()],
             fit=dict(u=u,v=v,k=k,individual=[fit([r])[-1] for r in base.values()]),
             lean=status,proof=stamp,checker=sha(ROOT/'lean/CheckPrefixInnovation.lean'),mirror=sha(work/'mirror/DecoderApp'),
             scope='R92 fixed header, TS explicit significance after first hit, no new decodable syntax'),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.names,a.work.resolve(),a.out.resolve())
