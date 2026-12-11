#!/usr/bin/env python3
"""Evaluate already-received cross-component magnitude evidence against native adaptive CABAC prices."""
import argparse
import json
from pathlib import Path

import numpy as np
from ts_grid_fit import TRAIN,native_table,penalty
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r44_axes import collect,load
from ts_support_fit import charge,odds_rows

GRID=np.arange(-255,256);FEE=np.array([penalty(v) for v in range(-510,511)])


def instrument(src):
    def once(s,k,v):
        if s.count(k)!=1:raise ValueError(f'cross-component site changed at {k}')
        return s.replace(k,v)
    complete=src.index('void CABACReader::transform_unit_coef(');ce=src.index('\n}\n',complete)
    src=src[:complete]+f'#include "{ROOT}/scripts/ts_r51_probe.h"\n'+src[complete:ce]+'\n  TsR51::observed.verify(tu);'+src[ce:]
    normal=src.index('void CABACReader::residual_coding_coef(');f=src.index('void CABACReader::residual_coding_subblock(');e=src.index('\n}\n',f)
    th=src.index('void CABACReader::residual_codingTS(');tb=src.index('void CABACReader::residual_coding_subblockTS(');te=src.index('\n}\n',tb)
    h,body,head,ts=src[normal:f],src[f:e],src[th:tb],src[tb:te]
    k='  cctx.setScanPosLast(tu.lastPos[compID]);';h=once(h,k,k+'\n  TsR51::observed.begin(tu,compID,false);')
    k='  CoeffCodingContext cctx(tu, compID, false, tu.cu->getBdpcmMode(compID));';head=once(head,k,k+'\n  TsR51::observed.begin(tu,compID,true);')
    k='m_binDecoder.decodeBin(sigCtxId)';read='TsR51::observed.read(m_binDecoder,sigCtxId,cctx,nextSigPos,0)'
    body=once(body,k,read);ts=once(ts,k,read)
    k='m_binDecoder.decodeBin(ctxId)';body=once(body,k,'(k==1?TsR51::observed.read(m_binDecoder,ctxId,cctx,nextSigPos,1):m_binDecoder.decodeBin(ctxId))')
    ts=once(ts,'m_binDecoder.decodeBin(gt1CtxId)','TsR51::observed.read(m_binDecoder,gt1CtxId,cctx,nextSigPos,1)')
    return src[:normal]+h+body+src[e:th]+head+ts+src[te:]


def select(cost,prior):
    v=cost+FEE[GRID-prior+510];ties=np.flatnonzero(v==v.min())
    return int(GRID[min(ties,key=lambda i:(abs(int(GRID[i])-prior),int(GRID[i])))])


def fit(cost):
    modes={}
    for mode in ('common','cbf','point','joint'):
        out=np.zeros((8,54),dtype=int)
        for f in range(8):
            classify={'common':lambda g:0,'cbf':lambda g:g//9,'point':lambda g:g%9,'joint':lambda g:g}[mode]
            for cls in {classify(v) for v in range(54)}:
                cells=[j for j in range(54) if classify(j)==cls]
                parent=0 if mode=='common' else modes['cbf' if mode=='joint' else 'common'][f][cells[0]]
                out[f,cells]=select(cost[f,cells].sum(axis=0),parent)
        modes[mode]=out.tolist()
    return modes


def report(w,names,models,role):
    prices=native_table();grid=odds_rows();points=[]
    for n in names:
        per,b=load(w,n)
        for mode,tab in models.items():
            ix=grid[np.asarray(tab)+255];diff=prices[ix]-prices
            for first in (0,1):
                h=per[1] if first else per.sum(axis=0);bits=int(b[first:].sum())
                v=(h*diff).sum(axis=(1,2,3));count=h.sum(axis=(1,2,3));base=(h*prices).sum(axis=(1,2,3))
                for scope,fs in [('all',list(range(8))),('TS',[4,5,6,7]),('ordinary_Y',[0,1]),('ordinary_C',[2,3])]:
                    delta=int(v[fs].sum());points.append(dict(name=n,role=role,mode=mode,first_poc=first,scope=scope,events=int(count[fs].sum()),
                       native=int(base[fs].sum()),delta_frac=delta,anchor_bits=bits,J_pct=100*delta/32768/bits))
    return points


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test']);p.add_argument('names',nargs='*')
    p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build_reader(instrument((ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()),a.build.resolve(),w)
        for n in a.names:collect(w,n,'R51','CheckComponentSupport.lean',8,54,True,'unavailable')
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='train':
        names=TRAIN;table=native_table();grid=odds_rows();cost={n:charge(load(w,n)[0].sum(axis=0),table,grid) for n in names}
        summed=sum(cost.values());model=fit(summed);path=out/'frozen.json';publish(path,json.dumps(model,separators=(',',':'))+'\n')
        rows=report(w,names,model,'development')
        for n in names:rows.extend(report(w,[n],fit(summed-cost[n]),'leave_one_out'))
    else:
        names=a.names;path=a.frozen;rows=report(w,names,json.loads(path.read_text()),'heldout')
    write_csv(out/'points.csv',rows);publish(out/'identity.json',json.dumps(dict(inputs={n:sha(w/n/'identity.json') for n in names},frozen=sha(path)),indent=2)+'\n')


if __name__=='__main__':main()
