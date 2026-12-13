#!/usr/bin/env python3
"""Compare stopped, minimax midpoint, endpoint blend and adaptive TS prices on fixed R92 pictures."""
import argparse
from collections import Counter
import csv
import gzip
import json
import os
from pathlib import Path
import re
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
from ts_r96_fixed import WORK as FIXED
from ts_r99_prefix import records,measure
from ts_r100_stopped import WORK as STOPPED
from ts_r101_build import WORK

MODEL=ROOT/'docs/experiments/results/r100_stopped/first/identity.json'


def run_arm(stream,path,sig,expected,rates,exe,k,arm):
    dest=path/str(arm)
    dest.mkdir()
    env={key:v for key,v in os.environ.items() if not key.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
    with (path/f'decode{arm}.log').open('xb') as fp,(dest/'trace.log').open('xb') as err:
        subprocess.run([str(exe),'-b',str(stream)],cwd=ROOT,env=dict(env,HHI_R99_K=str(k),
            HHI_R101_ARM=str(arm),TS_WIRE_DIR=str(dest)),stdout=fp,stderr=err,timeout=300,check=True)
    if check_log(path/f'decode{arm}.log',sig['frames'],True,True)[0]!=expected:
        raise ValueError('observer changed R92')
    trace=(dest/'trace.log').read_text().splitlines()
    data=''.join(t[5:]+'\n' for t in trace if t.startswith('R101 '))
    tally=sum((1 if z[1]==28 else -1)*z[5] for z in (list(map(int,t.split()[1:])) for t in trace if t.startswith('R78_P ')))
    payload,units=assemble(stream,dest,rates,version=None)
    if tally!=sum(x[-1] for x in records(data)) or 8*(len(payload)-stream.stat().st_size)!=sum(x['total'] for x in units):
        raise ValueError('different bit accounting')
    return data,units


def compare_events(name,baseline,mid,mix):
    seq={}
    for u,m,y in zip(records(baseline),records(mid),records(mix),strict=True):
        poc,i,h,s,j,b,q,c,t,d,a,z,cost=y
        if (u[:6]!=(i,h,s,j,b,q) or m[:-1]!=y[:-1] or m[-1]!=PRICE[c][b]-PRICE[j][b]
            or cost!=PRICE[d][b]-PRICE[j][b]):
            raise ValueError('trace mismatch')
        f=seq.setdefault(poc,Counter(events=0,eligible=0,changed=0,full=0,mid=0,edge=0,mix=0,wins=0,losses=0))
        f['events']+=1
        f['eligible']+=h>0
        f['changed']+=d!=j
        f['wins']+=cost<0
        f['losses']+=cost>0
        for key,r in zip(('full','mid','edge','mix'),(q,c,t,d)):
            f[key]+=PRICE[r][b]-PRICE[j][b]
        f['end_inner']=a+PRICE[j][b]-PRICE[q][b]
        f['end_outer']=z+PRICE[t][b]-PRICE[c][b]
    if not seq:raise ValueError(name+' missing TS events')
    return seq


def audit(name,k,work):
    src,cur,sig,pics,rd=paired(name,'reference')
    fixed,p=verify(FIXED/'v92'/name)
    baseline,raw=measure(name,k,STOPPED,True)
    if (fixed['inputs']['source']!=src['outputs']['stream.bin'] or fixed['inputs']['version']!=92 or
            fixed['inputs']['reference_receipt']!=sha(cur.parent/'ok.json')):
        raise ValueError('prior trajectory changed')
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:raise ValueError('wrong observer')
    with (p/'pictures.csv').open() as fp:
        rates={int(r['poc']):[int(r['base_bits'])+int(r['total'])] for r in csv.DictReader(fp)}
    if list(rates)!=list(rd):raise ValueError('wrong reference structure')
    inputs=dict(fixed=sha(p.parent/'ok.json'),baseline=baseline['receipt'],trained=sha(MODEL),
                build=sha(exe.parent/'build.json'),observer=sha(exe))
    dest=work/'checks'/name
    dest.mkdir(parents=True,exist_ok=True)
    if not (dest/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='check_',dir=dest))
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            half,hpic=run_arm(p/'stream.bin',Path(tmp),sig,pics,rates,exe,k,0)
            mix,mpic=run_arm(p/'stream.bin',Path(tmp),sig,pics,rates,exe,k,1)
        seq=compare_events(name,raw,half,mix)
        if list(seq)!=[poc for poc in rates if poc in seq]:raise ValueError('POC mismatch')
        group=[]
        for h,m in zip(hpic,mpic,strict=True):
            poc=m['poc']
            row=dict(name=name,poc=poc,bits=rates[poc][0])
            for key in ('events','eligible','changed','full','mid','edge','mix','wins','losses','end_inner','end_outer'):
                row[key]=seq.get(poc,Counter())[key]
            for label,arm in [('mid',h),('mix',m)]:
                for field in ['renorm','flush','escape','total']:
                    row[label+'_'+field]=arm[field]
            group.append(row)
        totals={field:sum(r[field] for r in group) for field in row if field not in ('name','poc','end_inner','end_outer')}
        if totals['full']!=baseline['delta_q15']:raise ValueError('full prediction changed')
        totals.update(active_pictures=len(seq),full_total=baseline['total'])
        (out/'mix.gz').write_bytes(gzip.compress(mix.encode(),mtime=0))
        write_csv(out/'pictures.csv',group)
        files=[out/f for f in ('mix.gz','pictures.csv')]
        sync_files(files)
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,summary=totals,
              outputs={f.name:sha(f) for f in files}),indent=2)+'\n')
    meta,out=verify(dest)
    if meta['inputs']!=inputs:raise ValueError('different inputs')
    row=dict(name=name,frames=len(rd),training=int(name in TRAIN),**meta['summary'],receipt=sha(dest/'ok.json'))
    print(name,[round(row[t]/32768,2) for t in ('full','mid','edge','mix')],
          [row[t+'_total'] for t in ('full','mid','mix')],flush=True)
    with (out/'pictures.csv').open() as fp:
        return row,list(csv.DictReader(fp)),gzip.decompress((out/'mix.gz').read_bytes()).decode()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    if len(set(a.names))!=len(a.names):p.error('duplicate cases')
    work=a.work.resolve()
    if any(sha(Path(k))!=v for k,v in load(work/'mirror/build.json').items()):
        raise ValueError('rebuild in a fresh folder after source changes')
    model=load(MODEL)
    if model['training']!=list(TRAIN):raise ValueError('unexpected training inputs')
    k=model['fit']['k']
    mant=(ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h').read_text().split('mantissa={',1)[1].split('};',1)[0]
    rows=[];pictures=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        proof=Path(tmp)/'witness'
        with proof.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(1,k,file=fp)
            print(3,*re.findall(r'\d+',mant),file=fp)
            for name in a.names:
                row,group,blob=audit(name,k,work)
                print(2,file=fp)
                fp.write(blob)
                rows.append(row);pictures.extend(group)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckPrefixMixture.lean',str(proof)],
                                         cwd=ROOT/'lean',text=True).strip()
        fields=('active_pictures','events','full','mid','edge','mix')
        expected=' '.join(f'{("pictures" if t==fields[0] else t)}={sum(row[t] for row in rows)}' for t in fields)
        if checked!=expected:raise ValueError(checked)
        witness=sha(proof)
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/'prices.csv',rows)
    write_csv(a.out/'pictures.csv',pictures)
    publish_text(a.out/'identity.json',json.dumps(dict(k=k,model=sha(MODEL),lean=checked,
        witness=witness,checker=sha(ROOT/'lean/CheckPrefixMixture.lean'),observer=sha(work/'mirror/DecoderApp'),
        scope='R92 fixed header diagnostic only, images with no TS events excluded from active_pictures'),indent=2)+'\n')
    print(checked)


if __name__=='__main__':main()
