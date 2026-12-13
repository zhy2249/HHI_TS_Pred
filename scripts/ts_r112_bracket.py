#!/usr/bin/env python3
"""Reconcile every explicit R82 skip price with the two R85/R86 changes on signed arithmetic outputs."""
import argparse
from collections import Counter,defaultdict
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
from ts_r85_fit import Event,RECORD,AREA,PRICE,TRAIN,group,project
from ts_r85_verify import paired
from ts_r86_boundary import adjust,BASE
from ts_r86_probe import WORK as R86,EDGE

WORK=ROOT/'runs/ts_r112'
SOURCE=ROOT/'runs/ts_r109/fixed'


def stream(name):
    ref,source,sig,pics,rd=paired(name,'reference')
    m,base=verify(SOURCE/'v82'/name)
    if (m['inputs']['version']!=82 or m['inputs']['reference_receipt']!=sha(source.parent/'ok.json')
        or m['inputs']['source']!=ref['outputs']['stream.bin']):raise ValueError('different control')
    observers=[(AREA/'observer/DecoderApp','HHI_R85_AUDIT'),(R86/'reader/DecoderApp','HHI_R86_EDGE')]
    if (load(observers[0][0].parent/'identity.json')[str(observers[0][0])]!=sha(observers[0][0]) or
        verify(R86/'edge'/TRAIN[0])[0]['inputs']['probe']!=sha(observers[1][0])):
        raise ValueError('unsigned observers')
    dest=WORK/'trace'/name
    dest.mkdir(exist_ok=True,parents=True)
    inputs=dict(versions=[sha(x) for x,_ in observers],r82=sha(base.parent/'ok.json'))
    if not (dest/'ok.json').exists():
        path=Path(tempfile.mkdtemp(dir=dest,prefix='read_'))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        files=[]
        for exe,key in observers:
            log=path/(key+'.log')
            data=path/(key+'.gz')
            with tempfile.TemporaryDirectory(dir=path) as td:
                raw=Path(td)/'events'
                with log.open('xb') as fp:
                    subprocess.run([str(exe),'-b',str(base/'stream.bin')],stdout=fp,stderr=subprocess.STDOUT,
                              cwd=ROOT,env=dict(env,**{key:str(raw)}),check=True,timeout=300)
                if check_log(log,len(rd),True,True)[0]!=pics:raise ValueError('nonidentical reception')
                data.write_bytes(gzip.compress(raw.read_bytes(),compresslevel=3,mtime=0))
            files.extend([log,data])
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=path.name,outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    meta,path=verify(dest)
    if meta['inputs']!=inputs:raise ValueError('original trace identity')
    temporal,edges=[gzip.decompress((path/(key+'.gz')).read_bytes()) for _,key in observers]
    model=load(R86/'model/identity.json')
    if model['prior']!=sha(BASE):raise ValueError('different odds')
    rows=load(BASE)['masses']
    for entry,edge in zip(RECORD.iter_unpack(temporal),EDGE.iter_unpack(edges),strict=True):
        e=Event(*entry)
        poc,x,y,w,h,ctx,k,base_row,bit,l,t,ls,ts=edge
        if (e.poc,e.x,e.y,e.w,e.h,e.ctx,e.row,e.bit)!=(poc,x,y,w,h,ctx,base_row,bit):
            raise ValueError('different event')
        g=group(e)
        bracket=project(rows,e)
        offset=sum(v>>1 for v in (l,t) if v>=0)-k
        actual=adjust(model['masses'][-1],bracket,offset)
        if PRICE[e.row][bit]!=e.cost or PRICE[e.raw][bit]!=e.native:raise ValueError('bad prices')
        yield e,g,k,offset,bracket,actual


def by_picture(name,version):
    _,source=verify(SOURCE/f'v{version}'/name)
    with (source/'pictures.csv').open() as fp:
        pocs={int(r['index']):int(r['poc']) for r in csv.DictReader(fp)}
    totals=defaultdict(Counter)
    for line in (source/'account.log').read_text().splitlines():
        if not line.startswith('R78_P '):continue
        i,mask,f,n,_,cost,*_=map(int,line.split()[1:])
        if f!=5:continue
        key=pocs[i]
        totals[key][mask]=cost
        totals[key]['events']=n
    return totals


def audit(name):
    versions=(82,85,86,109)
    charges={v:by_picture(name,v) for v in versions}
    groups=defaultdict(Counter);pictures=defaultdict(Counter)
    totals=Counter()
    for e,g,ctx,offset,b,q in stream(name):
        orig=PRICE[e.row][e.bit]
        mid=PRICE[b][e.bit];new=PRICE[q][e.bit]
        r=dict(events=1,ones=e.bit,raw_q15=e.native,r82_q15=orig-e.native,
               bracket_q15=mid-orig,edge_q15=new-mid,total_q15=new-e.native,
               prior=2*e.row+1,bracket=2*b+1,final=2*q+1,nonzero=e.target>0)
        groups[g].update(r)
        pictures[e.poc].update(r)
        totals.update(r)
    if not pictures:raise ValueError('missing events')
    for v in versions:
        if set(charges[v])!=set(pictures):raise ValueError('picture assignment')
        for poc,fee in charges[v].items():
            r=pictures[poc]
            inc=r['r82_q15']+(r['bracket_q15'] if v>=85 else 0)+(r['edge_q15'] if v>=86 else 0)
            if fee[0]!=r['raw_q15'] or fee[28]!=fee[0]+inc or fee['events']!=r['events']:
                raise ValueError(f'{name}: different fee at POC {poc} v{v}')
    signed=dict(name=name,trace=sha(WORK/'trace'/name/'ok.json'),**{
        'v'+str(v):sha(SOURCE/f'v{v}'/name/'ok.json') for v in versions})
    print(name,[round(totals[k]/32768,3) for k in ('r82_q15','bracket_q15','edge_q15','total_q15')],flush=True)
    return dict(name=name,**totals),[dict(name=name,group=g,**r) for g,r in sorted(groups.items())],[
        dict(name=name,poc=poc,**r) for poc,r in pictures.items()],signed


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if len(set(a.names))!=len(a.names):p.error('duplicates')
    rows=[];cells=[];frames=[];proof=[]
    for n in a.names:
        summary,bands,trace,m=audit(n)
        rows.append(summary);cells.extend(bands);frames.extend(trace);proof.append(m)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'prices.csv',rows);write_csv(a.out/'groups.csv',cells);write_csv(a.out/'pictures.csv',frames)
    publish_text(a.out/'identity.json',json.dumps(dict(sources=proof,r85=sha(BASE),r86=sha(R86/'model/identity.json'),
        units='prior, bracket and final are summed row midpoint numerators over 1024; charges in Q15 bits'),indent=2)+'\n')
