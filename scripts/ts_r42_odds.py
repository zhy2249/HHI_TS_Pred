#!/usr/bin/env python3
"""Collect causal native-window counts, freeze a finite odds tree, and replay its arithmetic output."""
import argparse
import csv
import json
import os
import subprocess
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_grid_fit import TRAIN, native_table
from ts_r20_group_replay import ROOT, build_reader
from ts_r20_results import publish, read_arm, write_csv
from ts_r20_window import sha

FAMILIES = 18
D = np.array([0, *(v for mag in range(1,65) for v in (-mag,mag))], dtype=np.int64)
J = np.arange(512, dtype=np.int64)
A = (64 + np.maximum(D,0)[:,None])*(2*J+1)
B = (64 + np.maximum(-D,0)[:,None])*(1023-2*J)
INDEX = np.minimum(511,512*A//(A+B))
FEE = np.array([32768*(2 + 2*((2*abs(int(d))-int(d>0)+1).bit_length()-1)) for d in D])
MODES = ('pooled','conditional')


def instrument_bins(source, wire):
    def insert(key, addition):
        nonlocal source
        if source.count(key) != 1:
            raise ValueError(f'native arithmetic hook moved at {key}')
        source = source.replace(key, addition+key)
    insert('void BinDecoderBase::start()\n{', f'#include "{ROOT}/scripts/ts_r42_probe.h"\n')
    key = '  uint32_t      lpsRange  = probModel.getLPS(m_range);'
    insert(key,'  const unsigned r42Range=m_range;\n')
    site = '  TsWire::trace.regular(' if wire else '  if (tsAudit) { tsAudit->bin('
    insert(site,'  TsR42::observed.event(ctxId,probModel,r42Range,lpsRange,bin);\n')
    scope = 'void BinDecoderBase::finish()\n{'
    if source.count(scope)!=1:
        raise ValueError('native finish changed')
    return source.replace(scope,scope+'\n  TsR42::observed.finish();')


def folder(name):
    p=ROOT/'runs/ts_rd_reference'/name
    if p.exists():return p
    long=ROOT/'runs/ts_rd_span'/name
    return long if long.exists() else ROOT/'runs/ts_r20/windows'/name


def witness(lines, path):
    publish(path,'\n'.join(l[6:] for l in lines if l.startswith('R42_V '))+'\n')
    return subprocess.check_output(['lake','env','lean','--run','CheckConditionalOdds.lean',str(path)],
                                   cwd=ROOT/'lean',text=True).strip()


def collect(work, name):
    ref,run=read_arm(folder(name),'reference')
    case=work/name;case.mkdir(exist_ok=True)
    receipt=case/'identity.json'
    if receipt.exists():
        saved=json.loads(receipt.read_text())
        if saved['stream']!=sha(run/'stream.bin') or saved['decoder']!=sha(work/'DecoderApp') or saved['hist']!=sha(case/'hist.npz'):
            raise ValueError('collector receipt differs')
        return
    log=case/'decode.log'
    with log.open('w') as dst:
        p=subprocess.run([str(work/'DecoderApp'),'-b',str(run/'stream.bin')],stdout=dst,stderr=subprocess.PIPE,check=True,text=True)
    pics,rd=check_log(run/'encode.log',32,False,False)
    if pics!=check_log(log,32,True,True)[0] or list(rd)!=list(range(32)):
        raise ValueError('original reconstruction or display order changed')
    hist=np.zeros((2,FAMILIES,3,512,2),dtype=np.int64)
    weights=[];pictures=[]
    lines=p.stderr.splitlines()
    for line in lines:
        if not line.startswith('R42_'):continue
        tag,*args=line.split();v=list(map(int,args))
        if tag=='R42_H':
            period,f,t,j,n0,n1=v;hist[period,f,t,j]=n0,n1
        elif tag=='R42_W':
            f,w,n=v;weights.append(dict(family=f,weight=w,bins=n))
        elif tag=='R42_P':
            poc,f,n,ones,price,width,changed=v
            pictures.append(dict(poc=poc,family=f,bins=n,ones=ones,native_frac=price,native_interval=width,changed=changed))
    prices=native_table()
    for period in range(2):
        for f in range(FAMILIES):
            sub=[v for v in pictures if (v['poc']!=0)==bool(period) and v['family']==f]
            h=hist[period,f]
            if (int(h.sum()),int((h*prices).sum()))!=(sum(v['bins'] for v in sub),sum(v['native_frac'] for v in sub)):
                raise ValueError('aggregated histogram differs from native fractional costs')
    if sum(v['bins'] for v in weights)!=hist.sum():raise ValueError('weight totals')
    np.savez_compressed(case/'hist.npz',hist=hist)
    write_csv(case/'weights.csv',weights);write_csv(case/'pictures.csv',pictures)
    check=witness(lines,case/'states.txt')
    publish(receipt,json.dumps(dict(name=name,stream=sha(run/'stream.bin'),decoder=sha(work/'DecoderApp'),
        hist=sha(case/'hist.npz'),pictures=sha(case/'pictures.csv'),weights=sha(case/'weights.csv'),
        source=sha(work/'Reader.cpp'),bits=[int(v[0]) for v in rd.values()],verified_md5=len(pics),lean=check),indent=2)+'\n')


def tree(h, prices):
    values = h[None,:,0]*prices[INDEX,0]+h[None,:,1]*prices[INDEX,1]
    prefix = np.pad(values.cumsum(axis=1),((0,0),(1,0)))
    def solve(a,b):
        costs=prefix[:,b]-prefix[:,a]+FEE
        k=int(costs.argmin());v=int(costs[k]);result=int(D[k])
        if b-a>1:
            m=(a+b)//2
            left,l=solve(a,m);right,r=solve(m,b);divided=32768+left+right
            if divided<v:return divided,[l,r]
        return v,result
    return solve(0,512)


def fill(node, dst):
    if isinstance(node,list):
        m=len(dst)//2;fill(node[0],dst[:m]);fill(node[1],dst[m:])
    else:dst[:]=node


def load_hist(work,name):
    p=work/name
    identity=json.loads((p/'identity.json').read_text())
    if sha(p/'hist.npz')!=identity['hist'] or sha(p/'pictures.csv')!=identity['pictures']:raise ValueError('fixed-q provenance mismatch')
    return np.load(p/'hist.npz')['hist'],np.array(identity['bits']),identity


def fit(work,out):
    if (out/'frozen.json').exists():raise ValueError('use existing frozen table or a fresh result folder')
    prices=native_table();h=sum(load_hist(work,name)[0].sum(axis=0) for name in TRAIN)
    trees={m:[] for m in MODES}
    for f in range(FAMILIES):
        base,node=tree(h[f].sum(axis=0),prices)
        parts=[tree(a,prices) for a in h[f]]
        shared=[node]*3
        trees['pooled'].append(shared)
        trees['conditional'].append([v[1] for v in parts] if sum(v[0] for v in parts)<base else shared)
    for name,forest in trees.items():
        tab=np.zeros((FAMILIES,3,512),dtype=int)
        for f,items in enumerate(forest):
            for t,item in enumerate(items):fill(item,tab[f,t])
        publish(out/(name+'.txt'),'\n'.join(' '.join(map(str,section)) for section in tab.reshape(-1,512))+'\n')
    publish(out/'frozen.json',json.dumps(dict(training=list(TRAIN),population='native bin count',trees=trees,
        training_hash={name:load_hist(work,name)[2]['hist'] for name in TRAIN},
        tables={m:sha(out/(m+'.txt')) for m in MODES}),separators=(',',':'))+'\n')


def score(work,out,frozen,names):
    meta=json.loads((frozen/'frozen.json').read_text());prices=native_table();points=[];components=[]
    for name in names:
        h,b,receipt=load_hist(work,name)
        for mode in MODES:
            path=frozen/(mode+'.txt')
            if sha(path)!=meta['tables'][mode]:raise ValueError('unfrozen table')
            d=np.loadtxt(path,dtype=int).reshape(FAMILIES,3,512)
            x=(64+np.maximum(d,0))*(2*J+1);y=(64+np.maximum(-d,0))*(1023-2*J)
            idx=np.minimum(511,512*x//(x+y));diff=prices[idx]-prices
            for after in range(2):
                hist=h[1] if after else h.sum(axis=0)
                delta=(hist*diff).sum(axis=(1,2,3));orig=(hist*prices).sum(axis=(1,2,3))
                n=hist.sum(axis=(1,2,3));changed=(hist.sum(axis=-1)*(idx!=J)).sum(axis=(1,2))
                bits=int(b[after:].sum())
                for family in range(FAMILIES):
                    components.append(dict(name=name,mode=mode,first_poc=after,family=family,bins=int(n[family]),
                        changed=int(changed[family]),base=int(orig[family]),delta=int(delta[family]),picture_bits=bits))
                for kind,scope in [('TS',slice(None,6)),('ordinary',slice(6,None)),('both',slice(None))]:
                    val=int(delta[scope].sum())
                    points.append(dict(name=name,role='development' if name in TRAIN else 'heldout',mode=mode,first_poc=after,
                        scope=kind,bins=int(n[scope].sum()),changed=int(changed[scope].sum()),frac_delta=val,picture_bits=bits,pct=100*val/32768/bits))
    write_csv(out/'points.csv',points);write_csv(out/'families.csv',components)
    publish(out/'identity.json',json.dumps(dict(frozen=sha(frozen/'frozen.json'),inputs={n:sha(work/n/'identity.json') for n in names}),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','fit','score','wire'])
    p.add_argument('names',nargs='*');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    out=a.out.resolve() if a.out else w
    out.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').is_file():
            src=(ROOT/'source/Lib/DecoderLib/BinDecoder.cpp').read_text();build_reader(instrument_bins(src,False),a.build.resolve(),w)
        for name in a.names:collect(w,name)
    elif a.action=='fit':fit(w,out)
    elif a.action=='score':score(w,out,a.frozen.resolve(),a.names)
    else:
        from ts_wire_replay import build_probe,run_case
        meta=json.loads((a.frozen/'frozen.json').read_text());table=a.frozen/'conditional.txt'
        if sha(table)!=meta['tables']['conditional']:raise ValueError('wrong frozen table')
        os.environ['HHI_R42_TABLE']=str(table.resolve())
        if not (w/'DecoderApp').is_file():build_probe(a.build.resolve(),w,ordinary='conditional')
        rows=[];ids=[]
        for name in a.names:
            rows.extend(run_case(w,out,folder(name),None,policies=(0,4,8,12),profile='conditional'))
            folder_out=w/name
            check=witness((folder_out/'trace.log').read_text().splitlines(),folder_out/'states.txt')
            ids.append(dict(name=name,lean=check,reference=rows[-4]['stream_sha'],decoder=sha(w/'DecoderApp'),
                       program_inputs=[sha(w/f) for f in ['Reader.cpp','Bin.cpp']],table=sha(table)))
        write_csv(out/'wire.csv',rows);publish(out/'wire_identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
