#!/usr/bin/env python3
"""Calibrate residual-sign probabilities using the actual sorted magnitudes available to both ends."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
from ts_grid_fit import TRAIN,native_table,penalty
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r44_axes import collect,load,witness
from ts_support_fit import GRID,charge,odds_rows

MODES=('native','amplitude','amplitude_rival','amplitude_basis','joint')
SHIFT=np.array(GRID)
FEES=np.array([penalty(t) for t in range(-510,511)])


def instrument(src,wire=False):
    fn=src.index('void CABACReader::residual_coding_sign(');end=src.index('\n}\n',fn)
    body=src[fn:end]
    key='  for (int k = 0; k < numPredSignsGt1; k++)'
    if body.count(key)!=1:raise ValueError('native sign ordering changed')
    body=body.replace(key,'  TsR45::observed.begin(tu,compID,numPredSigns,numPredSignsGt1);\n'+key)
    for ctx in ('ctxIdxGt1','ctxIdxEq1'):
        key=f'm_binDecoder.decodeBin({ctx})'
        if body.count(key)!=1:raise ValueError('native sign threshold changed')
        body=body.replace(key,f'TsR45::observed.read(m_binDecoder,{ctx},k)')
    inc=(f'#include "{ROOT}/scripts/ts_wire_trace.h"\n' if wire else '')+f'#include "{ROOT}/scripts/ts_r45_probe.h"\n'
    return src[:fn]+inc+body+src[end:]


def key(mode,g):
    band,rival,basis=g//16,g//4%4,g%4
    if mode=='native':return int(band>0)
    if mode=='amplitude':return band
    if mode=='amplitude_rival':return band,rival
    if mode=='amplitude_basis':return band,basis
    return band,rival,basis


def fit(costs):
    models={}
    for mode in MODES:
        model=np.zeros((4,80),dtype=int)
        prior={'native':None,'amplitude':'native','amplitude_rival':'amplitude',
               'amplitude_basis':'amplitude','joint':'amplitude_rival'}[mode]
        for f in range(4):
            for group in {key(mode,i) for i in range(80)}:
                cells=[i for i in range(80) if key(mode,i)==group]
                parent=0 if prior is None else models[prior][f][cells[0]]
                if prior is not None and any(models[prior][f][i]!=parent for i in cells):raise ValueError('non-nested partition')
                scores=costs[f,cells].sum(axis=0)+FEES[SHIFT-parent+510]
                best=min(np.flatnonzero(scores==scores.min()),key=lambda i:(abs(int(SHIFT[i])-parent),int(SHIFT[i])))
                model[f,cells]=SHIFT[best]
        models[mode]=model.tolist()
    return models


def report(w,names,models,role):
    rates=native_table();grid=odds_rows();rows=[];families=[]
    for name in names:
        hist,b=load(w,name)
        for mode,params in models.items():
            states=grid[np.asarray(params)+255];delta=rates[states]-rates
            for first,h in [(0,hist.sum(axis=0)),(1,hist[1])]:
                val=(h*delta).sum(axis=(1,2,3));baseline=(h*rates).sum(axis=(1,2,3));n=h.sum(axis=(1,2,3));bits=int(b[first:].sum())
                for fam in range(4):
                    families.append(dict(name=name,role=role,mode=mode,first_poc=first,family=fam,
                        bins=int(n[fam]),native_frac=int(baseline[fam]),delta=int(val[fam]),anchor_bits=bits))
                for scope,idx in [('Y',[0,1]),('CbCr',[2,3]),('all',list(range(4)))]:
                    d=int(val[idx].sum())
                    rows.append(dict(name=name,role=role,mode=mode,first_poc=first,scope=scope,bins=int(n[idx].sum()),delta=d,
                                anchor_bits=bits,pct=100*d/32768/bits))
    return rows,families


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test','wire'])
    p.add_argument('names',nargs='*');p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build_reader(instrument((ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()),a.build.resolve(),w)
        for name in a.names:collect(w,name,'R45','CheckSignAmplitude.lean',4,80,True)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='wire':
        from ts_wire_replay import build_probe,run_case
        table=json.loads(a.frozen.read_text())['joint'];path=w/'table.txt'
        publish(path,'\n'.join(' '.join(map(str,row)) for row in table)+'\n');os.environ['HHI_R45_TABLE']=str(path)
        if not (w/'DecoderApp').exists():build_probe(a.build.resolve(),w,ordinary='signamplitude')
        rows=[];ids=[]
        for name in a.names:
            rows.extend(run_case(w,out,folder(name),None,policies=(0,4,8,12),profile='signamplitude'))
            case=w/name;check=witness((case/'trace.log').read_text().splitlines(),case,'R45','CheckSignAmplitude.lean')
            ids.append(dict(name=name,stream=rows[-4]['stream_sha'],table=sha(path),decoder=sha(w/'DecoderApp'),states=check))
        write_csv(out/'wire.csv',rows);publish(out/'wire_identity.json',json.dumps(ids,indent=2)+'\n')
        return
    if a.action=='train':
        inputs=TRAIN;p0=native_table();ix=odds_rows()
        costs={n:charge(load(w,n)[0].sum(axis=0),p0,ix) for n in inputs}
        models=fit(sum(costs.values()));frozen=out/'frozen.json';publish(frozen,json.dumps(models,separators=(',',':'))+'\n')
        rows,fs=report(w,inputs,models,'development')
        for name in inputs:
            model=fit(sum(v for n,v in costs.items() if n!=name));r,t=report(w,[name],model,'leave_one_out');rows.extend(r);fs.extend(t)
    else:
        inputs=a.names;frozen=a.frozen;rows,fs=report(w,inputs,json.loads(frozen.read_text()),'heldout')
    write_csv(out/'points.csv',rows);write_csv(out/'families.csv',fs)
    publish(out/'identity.json',json.dumps(dict(frozen=sha(frozen),inputs={n:sha(w/n/'identity.json') for n in inputs}),indent=2)+'\n')


if __name__=='__main__':main()
