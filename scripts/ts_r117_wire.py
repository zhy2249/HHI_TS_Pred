#!/usr/bin/env python3
"""Verify R115-R117 on independently replayed R114 atomic decisions, same header and trajectory."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import tempfile
from hashlib import sha256

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r20_results import write_csv
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r85_mirror import assemble
from ts_r87_pool import project
from ts_r104_overlap import project as slope
from ts_r115_remainder import PRICE,R114,read
from ts_r116_near import trace
from ts_r117_build import CURVE,MODEL,WORK,TRAIN

ARMS=('R115','common','R116','R117')


def expected(name):
    first,_=read(name)
    second,ids=trace(name)
    model=load(MODEL)['model']
    k=load(CURVE)['k'];a,b=model['common']
    sums=[0]*4
    hashes=[sha256() for _ in ARMS]
    for one,two in zip(first,second,strict=True):
        w,h,l,t,ls,ts,s,j,y=one
        ll,tt,ctx,jj,yy,g=two
        if (l,t,j,y)!=(ll,tt,jj,yy):raise ValueError('different original evidence')
        choices=[slope(j,s,k)]
        if g:
            u,v=model['pools'][g-1]
            choices.extend(project(pair,j) for pair in [(a,b),(u,v),(u*b,v*a)])
        else:choices.extend([j,j,j])
        for i,q in enumerate(choices):
            hashes[i].update(f'R117 {l} {t} {ctx} {ls} {ts} {s} {j} {y} {q}\n'.encode())
            sums[i]+=PRICE[q][y]-PRICE[j][y]
    return [(h.hexdigest(),n,ids) for h,n in zip(hashes,sums)]


def audit(name,i,witness,work):
    src,origin,flags,pics,rd=paired(name,'reference')
    m,base=verify(R114/'fixed/v114'/name)
    if m['inputs']['reference_receipt']!=sha(origin.parent/'ok.json') or m['inputs']['version']!=114:
        raise ValueError('reference changed')
    exe=work/'mirror/DecoderApp'
    with (base/'pictures.csv').open() as fp:
        rates={int(r['poc']):[int(r['base_bits'])+int(r['total'])] for r in csv.DictReader(fp)}
    if list(rates)!=list(rd):raise ValueError('different picture order')
    valid,q15,ids=witness
    stream=base/'stream.bin'
    inputs=dict(arm=ARMS[i],sources=ids,binary=sha(exe),states=valid,observer=sha(exe.parent/'build.json'))
    dest=work/'wire'/ARMS[i]/name
    dest.mkdir(exist_ok=True,parents=True)
    if not (dest/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='test_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            path=Path(tmp)
            with (out/'decode.log').open('xb') as f,(path/'trace.log').open('xb') as err:
                subprocess.run([str(exe),'-b',str(stream)],env=dict(env,TS_WIRE_DIR=tmp,HHI_R117_ARM=str(i)),
                    stdout=f,stderr=err,cwd=ROOT,timeout=240,check=True)
            if check_log(out/'decode.log',len(rd),True,True)[0]!=pics:raise ValueError('changed reconstruction')
            h=sha256();observed=0
            with (path/'trace.log').open('rb') as fp:
                for line in fp:
                    if line.startswith(b'R117 '):h.update(line)
                    elif line.startswith(b'R78_P '):
                        t=list(map(int,line.split()[1:]))
                        observed+=(1 if t[1]==28 else -1)*t[5]
            if observed!=q15 or h.hexdigest()!=valid:raise ValueError('state or price mismatch')
            blob,units=assemble(stream,path,rates,version=None)
            fee={key:sum(v[key] for v in units) for key in ('interval_q15','renorm','flush','escape','total')}
            if 8*(len(blob)-stream.stat().st_size)!=fee['total']:raise ValueError('wrong file cost')
            write_csv(out/'pictures.csv',units)
        files=[out/'pictures.csv',out/'decode.log']
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,cost=q15,fee=fee,attempt=out.name,
                 outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    meta,_=verify(dest)
    if inputs!=meta['inputs'] or meta['cost']!=q15:raise ValueError('identity mismatch')
    return dict(name=name,arm=ARMS[i],training=int(name in TRAIN),bits=src['vcl_log_bits'],
                delta_q15=q15,**meta['fee'],receipt=sha(dest/'ok.json'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if len(set(a.names))!=len(a.names):p.error('duplicates')
    work=a.work.resolve()
    if any(sha(Path(f))!=v for f,v in load(work/'mirror/build.json').items()):raise ValueError('changed build')
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(work/'mirror/identity.json')[str(exe)]:raise ValueError('binary identity')
    records=[]
    for name in a.names:
        results=[audit(name,i,h,work) for i,h in enumerate(expected(name))]
        print(name,[(r['arm'],round(r['delta_q15']/32768,2),r['total']) for r in results],flush=True)
        records.extend(results)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'arms.csv',records)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,program=sha(exe),
          scope='matched R114 CABAC control, R114 header, counterfactual bytes only'),indent=2)+'\n')
