#!/usr/bin/env python3
"""TS selection flags: known size at both endpoints. Fit dyadic odds on two C cases, audit the exact arithmetic cost."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
from hashlib import sha256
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
from ts_r85_fit import PRICE
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r85_mirror import assemble
from ts_r87_pool import fit,project
from ts_r99_prefix import records
from ts_r115_remainder import R114,TRAIN
from ts_target_scope import GROUPS
from ts_r118_build import WORK

ARMS=('raw','common','area','luma','chroma')


def check_mirror_inputs(work):
    """A signed R114 observer uses its original CABACReader even after later syntax is added."""
    reader=ROOT/'source/Lib/DecoderLib/CABACReader.cpp'
    for path,h in load(work/'mirror/build.json').items():
        if Path(path)==reader:
            data=subprocess.check_output(['git','show',
                'e987716fa9713543cf3918e96c5ca638e9928394:source/Lib/DecoderLib/CABACReader.cpp'],cwd=ROOT)
            if sha256(data).hexdigest()!=h:raise ValueError('different R114 reader')
        elif sha(Path(path))!=h:raise ValueError('observer build input changed')


def histogram(data,cell=None):
    out=defaultdict(lambda:[0,0])
    for e in records(data):
        poc,c,joint,w,h,lw,lh,bits,enabled,cbf,sbt,bdpcm,f,intra,slice_i,disabled,j,y,q,cost=e
        if not (c in range(3) and (c,joint)!=(2,3) and f==int(c!=0) and
                w==1<<lw and h==1<<lh and max(lw,lh)<=min(bits,5) and
                enabled==cbf==1 and sbt==bdpcm==0 and 0<=j<512 and 0<=q<512 and
                y in (0,1) and cost==PRICE[q][y]-PRICE[j][y]):
            raise ValueError('invalid selection record')
        k=lw+lh if cell is None else cell(e)
        if not 0<=k<11:raise ValueError('out of table')
        out[f,k+1,j][y]+=1
    return out


def fit_model(data):
    models=[]
    for f in (0,1):
        one=fit(data,f,11)
        one['common']=[sum(m[i] for m in one['masses']) for i in (0,1)]
        models.append(one)
    return models


def mapped(model,arm,f,k,j):
    if arm=='raw' or (arm=='luma' and f==1) or (arm=='chroma' and f==0):return j
    pair=model[f]['common'] if arm=='common' else model[f]['pools'][k]
    return project(pair,j)


def table(model,arm,project_row=mapped):
    return ''.join(' '.join(str(project_row(model,arm,f,k,j)) for j in range(512))+'\n'
                   for f in range(2) for k in range(11))


def sample(name,work,arm='raw',model=None,*,cell=None,project_row=mapped,parse=histogram,label='R118 ',
           serialized=None,counter=None,version=114):
    if GROUPS[name.split('_')[1]] not in ('B','C'):raise ValueError('local RA B/C only')
    m,origin,sig,pics,rd=paired(name,'reference')
    if version not in (114,122,123,126,131,136):raise ValueError('missing arithmetic profile')
    record,base=verify(ROOT/f'runs/ts_r{version}/fixed/v{version}'/name)
    if record['inputs']['version']!=version or record['inputs']['reference_receipt']!=sha(origin.parent/'ok.json'):
        raise ValueError('wrong trajectory')
    with (base/'pictures.csv').open() as fp:
        bits={int(r['poc']):[int(r['base_bits'])+int(r['total'])] for r in csv.DictReader(fp)}
    if list(rd)!=list(bits):raise ValueError('unexpected POC order')
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:raise ValueError('binary mismatch')
    tab=table(model,arm,project_row) if serialized is None else serialized
    inputs=dict(source=sha(base.parent/'ok.json'),program=sha(exe),arm=arm,table=sha256(tab.encode()).hexdigest())
    dest=work/arm/name
    dest.mkdir(exist_ok=True,parents=True)
    if not (dest/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='trial_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('DMTCP_','TS_','HHI_R','LD_PRELOAD'))}
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            path=Path(tmp)
            source=base/'stream.bin'
            (path/'map').write_text(tab)
            with (out/'reader.log').open('xb') as log,(path/'trace.log').open('xb') as err:
                p=subprocess.run([str(exe),'-b',str(source)],cwd=ROOT,timeout=300,stdout=log,stderr=err,
                      env=dict(env,TS_WIRE_DIR=tmp,HHI_R118_TABLE=str(path/'map')))
            if p.returncode:
                publish_text(out/'failure.txt',(path/'trace.log').read_text(errors='replace')[-2200:])
                raise ValueError(f'trace failed in {out}')
            if check_log(out/'reader.log',len(rd),True,True)[0]!=pics:raise ValueError('changed images')
            lines=(path/'trace.log').read_text().splitlines()
            payload=''.join(line[len(label):]+'\n' for line in lines if line.startswith(label))
            parse(payload,cell)
            amount=sum((1 if t[1]==28 else -1)*t[5] for t in (list(map(int,x.split()[1:]))
                   for x in lines if x.startswith('R78_P ')))
            if amount!=sum(r[-1] for r in records(payload)):raise ValueError('Q15 mismatch')
            blob,parts=assemble(source,path,bits,version=None)
            fees={k:sum(t[k] for t in parts) for k in ('renorm','flush','escape','total')}
            if 8*(len(blob)-source.stat().st_size)!=fees['total'] or (arm=='raw' and blob!=source.read_bytes()):
                raise ValueError('byte mismatch')
            write_csv(out/'pictures.csv',parts)
            (out/'events.gz').write_bytes(gzip.compress(payload.encode(),mtime=0))
        files=[out/f for f in ('events.gz','reader.log','pictures.csv')]
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,fee=fees,amount=amount,attempt=out.name,
                         outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    receipt,folder=verify(dest)
    if inputs!=receipt['inputs']:raise ValueError('different input')
    payload=gzip.decompress((folder/'events.gz').read_bytes()).decode()
    h=parse(payload,cell)
    total=Counter(events=0,hits=0,changed=0,base_q15=0,delta_q15=0,good=0,bad=0)
    if counter is not None:total.update(counter(payload))
    for (f,k,j),(z,o) in (h.items() if counter is None else ()):
        q=project_row(model,arm,f,k-1,j)
        for y,n in enumerate((z,o)):
            d=PRICE[q][y]-PRICE[j][y]
            total.update(events=n,hits=n*y,changed=n*int(j!=q),base_q15=n*PRICE[j][y],
                         delta_q15=n*d,good=n*int(d<0),bad=n*int(d>0))
    if total['delta_q15']!=receipt['amount']:raise ValueError('changed charge')
    hits=sum(e[-3] for e in records(payload))
    if hits!=total['hits']:raise ValueError('hit count')
    row=dict(name=name,group=GROUPS[sig['sequence']],training=int(name in TRAIN),frames=len(rd),arm=arm,
              anchor_bits=m['vcl_log_bits'],**total,**receipt['fee'],receipt=sha(dest/'ok.json'))
    print(name,arm,total['hits'],total['events'],round(total['delta_q15']/32768,2),row['total'],flush=True)
    return row,payload,h


def audit(names,work,out,raw_only):
    check_mirror_inputs(work)
    dev={n:sample(n,work) for n in TRAIN}
    if raw_only:
        for name in names:
            if name not in dev:sample(name,work)
        return
    models=fit_model([v[2] for v in dev.values()])
    cases=list(dict.fromkeys([*TRAIN,*names]))
    results=[];cells=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        witness=Path(tmp)/'fit'
        with witness.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            for f,model in enumerate(models):
                den=math.lcm(*(u+v for u,v in model['pools']))
                print(1,f,den,file=fp)
                for (a,b),(u,v) in zip(model['masses'],model['pools'],strict=True):
                    print(2,f,a,b,den*u//(u+v),u,v,file=fp)
            for name in cases:
                reference,events,hist=dev[name] if name in TRAIN else sample(name,work)
                rows={'raw':reference};rawLines=list(records(events));by=defaultdict(Counter)
                print(3,reference['training'],file=fp)
                for arm in ARMS[1:]:
                    row,stream,new=sample(name,work,arm,models)
                    if hist!=new:raise ValueError('different CBF and flag trajectory')
                    for x,y in zip(rawLines,records(stream),strict=True):
                        if x[:-2]!=y[:-2] or y[-2]!=mapped(models,arm,x[12],x[5]+x[6],x[16]):
                            raise ValueError('wrong order, row or flag')
                    rows[arm]=row
                if rows['area']['delta_q15']!=rows['luma']['delta_q15']+rows['chroma']['delta_q15']:
                    raise ValueError('nonadditive fractional decomposition')
                results.extend(rows.values())
                for e in rawLines:
                    poc,c,joint,w,h,lw,lh,bits,enabled,cbf,sbt,bdpcm,f,intra,slice_i,disabled,j,y,_,_=e
                    k=lw+lh
                    q=mapped(models,'area',f,k,j);g=mapped(models,'common',f,k,j)
                    print(4,c,joint,w,h,lw,lh,bits,enabled,cbf,sbt,bdpcm,f,j,y,q,g,file=fp)
                    by[c,k,intra,slice_i,disabled].update(events=1,ones=y,nominal=2*j+1,adjusted=2*q+1,
                                        base_q15=PRICE[j][y],area_q15=PRICE[q][y]-PRICE[j][y],common_q15=PRICE[g][y]-PRICE[j][y])
                cells.extend(dict(name=name,component=c,log2area=k,intra=ip,slice_i=si,ts_disabled=dis,**v)
                   for (c,k,ip,si,dis),v in sorted(by.items()))
        status=subprocess.check_output(['lake','env','lean','--run','CheckTSSelection.lean',str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        count=sum(r['events'] for r in results if r['arm']=='raw')
        common,area=[sum(r['delta_q15'] for r in results if r['arm']==k) for k in ('common','area')]
        if status!=f'events={count} common={common} area={area}':raise ValueError(status)
        proof=sha(witness)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',results);write_csv(out/'cells.csv',cells)
    publish_text(out/'identity.json',json.dumps(dict(training=TRAIN,models=models,checked=status,witness=proof,
       checker=sha(ROOT/'lean/CheckTSSelection.lean'),binary=sha(work/'mirror/DecoderApp'),
       scope='R114 explicit TS flags, actual reader and arithmetic bytes at fixed SPS, diagnostic only'),indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path)
    p.add_argument('--raw-only',action='store_true')
    a=p.parse_args()
    if not a.raw_only and not a.out:p.error('missing output directory')
    audit(a.names,a.work.resolve(),a.out,a.raw_only)
