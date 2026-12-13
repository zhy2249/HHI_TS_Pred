#!/usr/bin/env python3
"""Price the R112 bypass, R113 two neutral mixtures and R114 budgeted mixture on the R109 range coder."""
import argparse
import csv
import gzip
from hashlib import sha256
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
from ts_r85_mirror import assemble
from ts_r113_bet import observations,advance,blend,PRICE,SOURCE,INPUT
from ts_r114_build import WORK

ARMS=('edge_only','picture','layer','budget')


def verify_observer(work):
    # The diagnostic was built BEFORE the production R114 source changed
    # TsTemporal.h. Pin its exact R109 header object, never substitute the
    # current implementation for a reference used in historical pricing.
    header=ROOT/'source/Lib/CommonLib/TsTemporal.h'
    for f,h in load(work/'mirror/build.json').items():
        if Path(f)==header:
            original=subprocess.check_output(['git','show',
                'd78c1285050ba58d88cb30388bc827d90b521dbb:source/Lib/CommonLib/TsTemporal.h'],cwd=ROOT)
            if sha256(original).hexdigest()!=h:raise ValueError('not the frozen R109 header')
        elif sha(Path(f))!=h:raise ValueError('build changed')
    binary=load(work/'mirror/identity.json')
    for f,h in binary.items():
        if sha(Path(f))!=h:raise ValueError('observer dependency changed')


def trace(name):
    biased={};witness=sha256();tallies=[0]*4;count=0
    for e,g,off,a,b,c,p,l,s,t in observations(name):
        key=max(e.poc-1,0)//32,e.tid,b<c
        v=biased.get(key,5*32768)
        q=blend(b,c,v)
        for i,row in enumerate((b,p,l,q)):tallies[i]+=PRICE[row][e.bit]-PRICE[c][e.bit]
        witness.update(f'R114 {e.poc} {e.tid} {e.row} {a} {b} {c} {p} {l} {q} {e.bit} {s} {t} {v}\n'.encode())
        biased[key]=advance(v,PRICE[b][e.bit]-PRICE[c][e.bit])
        count+=1
    return witness.hexdigest(),count,tallies


def measure(name,branch,expected,work):
    ref,path,sig,pics,rd=paired(name,'reference')
    m,source=verify(SOURCE/'v109'/name)
    if (m['inputs']['reference_receipt']!=sha(path.parent/'ok.json') or m['inputs']['version']!=109 or
        m['inputs']['source']!=ref['outputs']['stream.bin']):raise ValueError('different source')
    with (source/'pictures.csv').open() as fp:
        sizes={int(r['poc']):[int(r['base_bits'])+int(r['total'])] for r in csv.DictReader(fp)}
    if list(sizes)!=list(rd):raise ValueError('reordered')
    stream=source/'stream.bin'
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:raise ValueError('observer')
    dest=work/'wire'/ARMS[branch]/name
    dest.mkdir(exist_ok=True,parents=True)
    digest,n,charges=expected
    inputs=dict(program=sha(exe),branch=branch,r109=sha(source.parent/'ok.json'),states=digest,
                origin=sha(INPUT/'trace'/name/'ok.json'),protocol=sha(exe.parent/'build.json'))
    if not (dest/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='trial_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            area=Path(tmp)
            with (out/'decoder.log').open('xb') as fp,(area/'trace.log').open('xb') as err:
                status=subprocess.run([str(exe),'-b',str(stream)],env=dict(env,HHI_R114_MODE=str(branch),TS_WIRE_DIR=tmp),
                            cwd=ROOT,check=False,timeout=300,stdout=fp,stderr=err)
            if status.returncode:
                publish_text(out/'failure.txt',(area/'trace.log').read_text(errors='replace')[-1200:])
                raise ValueError(str(out))
            if check_log(out/'decoder.log',len(rd),True,True)[0]!=pics:raise ValueError('receiver')
            lines=(area/'trace.log').read_bytes().splitlines(keepends=True)
            captured=b''.join(x for x in lines if x.startswith(b'R114 '))
            if sha256(captured).hexdigest()!=digest:
                (out/'disagreement.gz').write_bytes(gzip.compress(captured,mtime=0))
                raise ValueError('nonidentical predictors in '+str(out))
            cost=sum((1 if v[1]==28 else -1)*v[5] for v in (list(map(int,t.split()[1:])) for t in lines if t.startswith(b'R78_P ')))
            if cost!=charges[branch]:raise ValueError('charge')
            blob,packets=assemble(stream,area,sizes,version=None)
            costs={k:sum(r[k] for r in packets) for k in ('interval_q15','renorm','flush','escape','total')}
            if costs['total']!=8*(len(blob)-stream.stat().st_size):raise ValueError('file cost')
            write_csv(out/'pictures.csv',packets)
            if branch==3:(out/'states.gz').write_bytes(gzip.compress(captured,mtime=0))
        files=[out/'decoder.log',out/'pictures.csv']
        if branch==3:files.append(out/'states.gz')
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,fee=costs,cost=cost,
             outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    meta,folder=verify(dest)
    if (meta['inputs']!=inputs or meta['cost']!=charges[branch] or
        (branch==3 and sha256(gzip.decompress((folder/'states.gz').read_bytes())).hexdigest()!=digest)):
        raise ValueError('identity changed')
    return dict(name=name,frames=len(rd),arm=ARMS[branch],events=n,q15=charges[branch],
        **meta['fee'],receipt=sha(dest/'ok.json'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    opt=p.parse_args()
    if len(set(opt.names))!=len(opt.names):p.error('duplicates')
    work=opt.work.resolve()
    verify_observer(work)
    rows=[]
    for n in opt.names:
        oracle=trace(n)
        results=[measure(n,b,oracle,work) for b in range(4)]
        rows.extend(results)
        print(n,[(x['arm'],round(x['q15']/32768,2),x['total']) for x in results],flush=True)
    opt.out.mkdir(exist_ok=True,parents=True)
    write_csv(opt.out/'points.csv',rows)
    publish_text(opt.out/'identity.json',json.dumps(dict(observer=sha(work/'mirror/DecoderApp'),
              units='relative to R109 skip rows; physical deltas with R109 header, no assigned candidate version',
              arms=ARMS),indent=2)+'\n')
