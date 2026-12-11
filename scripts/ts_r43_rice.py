#!/usr/bin/env python3
"""Measure native Rice words and solve a prefix-length assignment for the finite short heads."""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_grid_fit import TRAIN


def source():
    text=(ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()
    key='void CABACReader::residual_coding_coef(TransformUnit &tu, CompID compID, CUCtx &cuCtx)\n{'
    if text.count(key)!=1:raise ValueError('native TU hook changed')
    text=text.replace(key,f'#include "{ROOT}/scripts/ts_r43_probe.h"\n'+key+'\n  TsR43::observed.begin(tu.cu->slice->m_poc);')
    start=text.index('void CABACReader::residual_coding_subblock(')
    ts=text.index('void CABACReader::residual_coding_subblockTS(')
    one,two=text[start:ts],text[ts:]
    for name,kind in [('ricePar','0'),('rice','1+(state&1)')]:
        line=f'int rem = m_binDecoder.decodeRemAbsEP({name}, COEF_REMAIN_BIN_REDUCTION, cctx.maxLog2TrDRange());'
        if one.count(line)!=1:raise ValueError('native ordinary Rice hook changed')
        one=one.replace(line,line+f'\n    TsR43::observed.note(int(cctx.compID()),{kind},{name},cctx.maxLog2TrDRange(),rem);')
    line='int rem  = m_binDecoder.decodeRemAbsEP(rice, COEF_REMAIN_BIN_REDUCTION, cctx.maxLog2TrDRange());'
    if two.count(line)!=1:raise ValueError('native TS Rice hook changed')
    two=two.replace(line,line+'\n      TsR43::observed.note(int(cctx.compID()),cutoffVal==0?3:(cutoffVal==2?4:5),rice,cctx.maxLog2TrDRange(),rem);')
    return text[:start]+one+two


def collect(work,name):
    _,run=read_arm(folder(name),'reference');dest=work/name;dest.mkdir(exist_ok=True)
    receipt=dest/'identity.json';raw=dest/'hist.npz'
    if receipt.exists():
        a=json.loads(receipt.read_text())
        if a['stream']!=sha(run/'stream.bin') or a['hist']!=sha(raw) or a['decoder']!=sha(work/'DecoderApp'):raise ValueError('stale Rice receipt')
        return
    with (dest/'decode.log').open('w') as f:
        res=subprocess.run([str(work/'DecoderApp'),'-b',str(run/'stream.bin')],stdout=f,stderr=subprocess.PIPE,check=True,text=True)
    md5,rd=check_log(run/'encode.log',32,False,False)
    if md5!=check_log(dest/'decode.log',32,True,True)[0] or list(rd)!=list(range(32)):raise ValueError('Current mismatch')
    rows=[];witness=[]
    for l in res.stderr.splitlines():
        if l.startswith('R43_H '):
            poc,c,f,k,h,n,cost,eligible=map(int,l[6:].split())
            if eligible not in (0,n):raise ValueError('mixed Rice dynamic ranges require extending the histogram')
            rows.append((poc,c,f,k,h,n,cost,eligible))
        if l.startswith('R43_V '):witness.append(l[6:])
    if not rows:raise ValueError('empty histogram')
    np.savez_compressed(raw,rows=np.asarray(rows,dtype=np.int64));file=dest/'states.txt'
    publish(file,'\n'.join(witness)+'\n')
    check=subprocess.check_output(['lake','env','lean','--run','CheckRiceHead.lean',str(file)],cwd=ROOT/'lean',text=True).strip()
    publish(receipt,json.dumps(dict(name=name,stream=sha(run/'stream.bin'),decoder=sha(work/'DecoderApp'),
        source=sha(work/'Reader.cpp'),hist=sha(raw),bits=[int(x[0]) for x in rd.values()],md5=len(md5),lean=check),indent=2)+'\n')


def data(work,name):
    p=work/name;meta=json.loads((p/'identity.json').read_text())
    if sha(p/'hist.npz')!=meta['hist']:raise ValueError('wrong native Rice population')
    return np.load(p/'hist.npz')['rows'],meta['bits']


def assign(hist,k):
    m=min(3,k);width=1<<m
    group=np.arange(5*width)//width
    mass=hist + (16 >> group)
    order=sorted(range(len(mass)),key=lambda i:(-int(mass[i]),i))
    ranks=[0]*len(mass)
    # Keep native ranks when the optimal length is unchanged.
    for g in range(5):
        members=order[g*width:(g+1)*width];slots=list(range(g*width,(g+1)*width))
        for i in members:
            if i in slots:ranks[i]=i
        rest=[i for i in members if i not in slots]
        free=[i for i in slots if i not in members]
        for i,j in zip(sorted(rest),free):ranks[i]=j
    # Column prices are separated by the boundary frequencies in sorted order.
    v=[0]
    for g in range(1,5):v.append(v[-1]+int(mass[order[g*width]]))
    u=[int(mass[i])*int(group[ranks[i]])-v[group[ranks[i]]] for i in range(len(mass))]
    if sorted(ranks)!=list(range(len(mass))) or any(u[i]+v[g]>mass[i]*g for i in range(len(mass)) for g in range(5)):
        raise ValueError('assignment dual or gate failed')
    return list(map(int,ranks)),list(map(int,mass)),u,v


def fit(tables):
    h=np.zeros((2,6,8,40),dtype=np.int64)
    for rows in tables:
        for _,c,f,k,head,n,_,eligible in rows:
            if eligible and head<(5<<min(k,3)):h[int(c>0),f,k,head]+=n
    out={};cert=[]
    for c in range(2):
        for f in range(6):
            for k in range(8):
                n=5<<min(k,3);r,m,u,v=assign(h[c,f,k,:n],k);out[f'{c} {f} {k}']=r
                cert.append(' '.join(map(str,[c,f,k,*v,*m,*r,*u])))
    return out,cert


def evaluate(work,names,tab,role):
    points=[];pictures=[]
    for name in names:
        rows,bits=data(work,name);stats=np.zeros((32,3,6,4),dtype=np.int64)
        for poc,c,f,k,head,n,price,eligible in rows:
            m=min(3,k);size=5<<m;diff=0
            if eligible and head<size:
                r=tab[f'{int(c>0)} {f} {k}'][head];diff=(r>>m)-(head>>m)
            stats[poc,c,f]+=[n,price,int(diff!=0)*n,diff*n]
        for poc in range(32):
            for c in range(3):
                for f in range(6):
                    n,price,changed,delta=map(int,stats[poc,c,f])
                    if n:pictures.append(dict(name=name,role=role,poc=poc,component=c,kind=f,words=n,ep_bits=price,changed=changed,delta=delta,anchor_bits=bits[poc]))
        for start in (0,1):
            baseline=sum(bits[start:])
            for tag,groups in [('TS',slice(3,6)),('ordinary_GTN',slice(0,1)),('ordinary_bypass',slice(1,3)),('all',slice(None))]:
                n,price,changed,delta=map(int,stats[start:,:,groups,:].sum(axis=(0,1,2)))
                points.append(dict(name=name,role=role,first_poc=start,scope=tag,words=n,native_EP=price,changed=changed,
                                   bits=delta,anchor_bits=baseline,pct=100*delta/baseline))
    return points,pictures


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test','bound'])
    p.add_argument('names',nargs='*');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path)
    p.add_argument('--frozen',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build_reader(source(),a.build.resolve(),w)
        for name in a.names:collect(w,name)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='bound':
        points=[]
        for name in a.names:
            rows,b=data(w,name);classes={};native=0
            for _,c,f,k,h,n,_,ok in rows:
                if not ok:continue
                m=min(3,k);size=5<<m
                v=classes.setdefault((int(c>0),int(f),int(k)),np.zeros(size+1,dtype=np.int64))
                v[h]+=n;native+=n*(5 if h==size else 1+m+(h>>m))
            ideal=0.
            for v in classes.values():
                positive=v[v>0]
                ideal+=float((positive*np.log2(v.sum()/positive)).sum())
            points.append(dict(name=name,observed_head_bits=int(native),optimistic_entropy_bits=ideal,
                picture_bits=sum(b),oracle_pct=100*(ideal-native)/sum(b)))
        write_csv(out/'head_bound.csv',points)
        return
    if a.action=='train':
        raw={n:data(w,n)[0] for n in TRAIN}
        tab,cert=fit(list(raw.values()));publish(out/'frozen.json',json.dumps(tab,separators=(',',':'))+'\n')
        publish(out/'certificate.txt','\n'.join(cert)+'\n')
        rows,pics=evaluate(w,TRAIN,tab,'development')
        for name in TRAIN:
            t,_=fit([v for n,v in raw.items() if n!=name]);r,pp=evaluate(w,[name],t,'leave_one_out');rows.extend(r);pics.extend(pp)
        ids=TRAIN
    else:
        tab=json.loads(a.frozen.read_text());rows,pics=evaluate(w,a.names,tab,'heldout');ids=a.names
    write_csv(out/'points.csv',rows);write_csv(out/'pictures.csv',pics)
    publish(out/'identity.json',json.dumps(dict(inputs={n:sha(w/n/'identity.json') for n in ids},
        frozen=sha(out/'frozen.json' if a.action=='train' else a.frozen)),indent=2)+'\n')


if __name__=='__main__':main()
