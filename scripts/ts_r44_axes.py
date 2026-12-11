#!/usr/bin/env python3
"""Test separable amplitude support on the native scan and actual CABAC probabilities."""
import argparse
import json
import os
import subprocess
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_grid_fit import TRAIN,native_table
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import D,INDEX,FEE,folder

MODES=('native_row','span','line','joint')


def instrument(src,wire=False):
    def replace(block,old,new):
        if block.count(old)!=1:raise ValueError(f'coefficient scan site changed at {old}')
        return block.replace(old,new)
    normal=src.index('void CABACReader::residual_coding_coef(')
    fn=src.index('void CABACReader::residual_coding_subblock(');end=src.index('\n}\n',fn)
    ts=src.index('void CABACReader::residual_codingTS(')
    sub=src.index('void CABACReader::residual_coding_subblockTS(');stop=src.index('\n}\n',sub)
    head,body,tshead,tsbody=src[normal:fn],src[fn:end],src[ts:sub],src[sub:stop]
    key='  cctx.setScanPosLast(tu.lastPos[compID]);'
    head=replace(head,key,key+'\n  TsR44::observed.begin(tu,compID,cctx,false);')
    key='  CoeffCodingContext cctx(tu, compID, false, tu.cu->getBdpcmMode(compID));'
    tshead=replace(tshead,key,key+'\n  TsR44::observed.begin(tu,compID,cctx,true);')
    sig='m_binDecoder.decodeBin(sigCtxId)'
    for is_ts in (False,True):
        current=tsbody if is_ts else body
        current=replace(current,sig,'TsR44::observed.read(m_binDecoder,sigCtxId,cctx,nextSigPos,0)')
        if is_ts:
            current=replace(current,'m_binDecoder.decodeBin(gt1CtxId)','TsR44::observed.read(m_binDecoder,gt1CtxId,cctx,nextSigPos,1)')
            key='    lastScanPosPass1 = nextSigPos;'
            current=replace(current,key,'    TsR44::observed.mark(cctx,nextSigPos,std::abs(int(coeff[blkPos])));\n'+key)
            key='      tcoeff += (scanPos <= lastScanPosPass1) ? (rem << 1) : rem;'
            current=replace(current,key,key+'\n      if(scanPos>lastScanPosPass1)TsR44::observed.mark(cctx,scanPos,tcoeff);')
            tsbody=current
        else:
            key='m_binDecoder.decodeBin(ctxId)'
            current=replace(current,key,'(k==1?TsR44::observed.read(m_binDecoder,ctxId,cctx,nextSigPos,1):m_binDecoder.decodeBin(ctxId))')
            key='    state = int((stateTransTable >> ((state << 3) + ((coeff[blkPos] & 1) << 2))) & 15);'
            current=replace(current,key,'    TsR44::observed.mark(cctx,nextSigPos,coeff[blkPos]);\n'+key)
            key='    TCoeff tcoeff = (rem == pos0 ? 0 : rem < pos0 ? rem + 1 : rem);'
            current=replace(current,key,key+'\n    TsR44::observed.mark(cctx,scanPos,tcoeff);')
            body=current
    inc=(f'#include "{ROOT}/scripts/ts_wire_trace.h"\n' if wire else '')+f'#include "{ROOT}/scripts/ts_r44_probe.h"\n'
    return src[:normal]+inc+head+body+src[end:ts]+tshead+tsbody+src[stop:]


def witness(lines,dest,tag="R44",checker="CheckAxisSupport.lean"):
    path=dest/'states.txt';publish(path,'\n'.join(x[6:] for x in lines if x.startswith(tag+'_V '))+'\n')
    return subprocess.check_output(['lake','env','lean','--run',checker,str(path)],cwd=ROOT/'lean',text=True).strip()


def collect(work,name,tag="R44",checker="CheckAxisSupport.lean",family_count=8,cell_count=9,has_ones=False,last_name="changed"):
    _,ref=read_arm(folder(name),'reference');dest=work/name;dest.mkdir(exist_ok=True)
    rec=dest/'identity.json';hp=dest/'hist.npz'
    if rec.exists():
        identity=json.loads(rec.read_text())
        if identity['hist']!=sha(hp) or identity['decoder']!=sha(work/'DecoderApp') or identity['stream']!=sha(ref/'stream.bin'):raise ValueError('wrong axis provenance')
        return
    with (dest/'decode.log').open('w') as f:
        result=subprocess.run([str(work/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=f,stderr=subprocess.PIPE,text=True,check=True)
    md5,rd=check_log(ref/'encode.log',32,False,False)
    if md5!=check_log(dest/'decode.log',32,True,True)[0] or list(rd)!=list(range(32)):raise ValueError('anchor decode or picture order')
    lines=result.stderr.splitlines();hist=np.zeros((2,family_count,cell_count,512,2),dtype=np.int64);pics=[]
    for l in lines:
        if l.startswith(tag+'_H '):
            period,f,g,j,z,o=map(int,l[6:].split());hist[period,f,g,j]=z,o
        if l.startswith(tag+'_P '):
            poc,f,n,*tail=map(int,l[6:].split());cost,changed=tail[-2:]
            row=dict(poc=poc,family=f,bins=n,native_frac=cost);row[last_name]=changed
            if has_ones:row['ones']=tail[0]
            pics.append(row)
    table=native_table()
    for per in range(2):
        for f in range(family_count):
            subset=[x for x in pics if x['family']==f and (x['poc']!=0)==bool(per)]
            if has_ones and hist[per,f,:,:,1].sum()!=sum(x['ones'] for x in subset):raise ValueError('observed positives mismatch')
            if hist[per,f].sum()!=sum(x['bins'] for x in subset) or (hist[per,f]*table).sum()!=sum(x['native_frac'] for x in subset):
                raise ValueError('native row histogram mismatch')
    np.savez_compressed(hp,hist=hist);write_csv(dest/'pictures.csv',pics)
    check=witness(lines,dest,tag,checker)
    publish(rec,json.dumps(dict(name=name,stream=sha(ref/'stream.bin'),decoder=sha(work/'DecoderApp'),source=sha(work/'Reader.cpp'),
        hist=sha(hp),bits=[int(v[0]) for v in rd.values()],md5=len(md5),lean=check),indent=2)+'\n')


def load(work,name):
    f=work/name;meta=json.loads((f/'identity.json').read_text())
    if sha(f/'hist.npz')!=meta['hist']:raise ValueError('histogram mismatch')
    return np.load(f/'hist.npz')['hist'],np.array(meta['bits'])


def group(j,mode):
    x,y=j%3,j//3
    if mode=='native_row':return 0
    if mode=='span':return int(x>0)+2*int(y>0)
    if mode=='line':return int(x==2)+2*int(y==2)
    return j


def fit(hist,table):
    fitted={}
    for mode in MODES:
        model=np.zeros((8,9),dtype=np.int64)
        for f in range(8):
            for g in set(group(j,mode) for j in range(9)):
                cells=[j for j in range(9) if group(j,mode)==g]
                h=hist[f,cells].sum(axis=0)
                v=(table[INDEX]*h).sum(axis=(1,2))+FEE
                model[f,cells]=int(D[v.argmin()])
        fitted[mode]=model.tolist()
    return fitted


def evaluate(work,names,fitted,role):
    p=native_table();points=[];families=[]
    lut={int(d):INDEX[i] for i,d in enumerate(D)}
    for name in names:
        hist,b=load(work,name)
        for mode in MODES:
            params=fitted[mode]
            ix=np.asarray([[lut[t] for t in f] for f in params])
            for first,h in [(0,hist.sum(axis=0)),(1,hist[1])]:
                delta=(h*(p[ix]-p)).sum(axis=(1,2,3));raw=(h*p).sum(axis=(1,2,3));n=h.sum(axis=(1,2,3));bits=int(b[first:].sum())
                for tag,idx in [('ts',[4,5,6,7]),('ordinary_sig',[0,2]),('ordinary_gt1',[1,3]),('both',list(range(8)))]:
                    val=int(delta[idx].sum())
                    points.append(dict(name=name,role=role,mode=mode,first_poc=first,scope=tag,bins=int(n[idx].sum()),anchor_bits=bits,
                         native_frac=int(raw[idx].sum()),delta=val,pct=100*val/32768/bits))
                for f in range(8):
                    families.append(dict(name=name,role=role,mode=mode,first_poc=first,family=f,bins=int(n[f]),native_frac=int(raw[f]),delta=int(delta[f])))
    return points,families


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test','wire'])
    p.add_argument('names',nargs='*');p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path)
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build_reader(instrument((ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()),a.build.resolve(),w)
        for n in a.names:collect(w,n)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='wire':
        from ts_wire_replay import build_probe,run_case
        fitted=json.loads(a.frozen.read_text());path=w/'table.txt'
        publish(path,'\n'.join(' '.join(map(str,v)) for v in fitted['joint'])+'\n');os.environ['HHI_R44_TABLE']=str(path)
        if not (w/'DecoderApp').exists():build_probe(a.build.resolve(),w,ordinary='axes')
        rows=[];ids=[]
        for name in a.names:
            rows.extend(run_case(w,out,folder(name),None,policies=(0,4,8,12),profile='axes'))
            dest=w/name;check=witness((dest/'trace.log').read_text().splitlines(),dest)
            ids.append(dict(name=name,stream=rows[-4]['stream_sha'],decoder=sha(w/'DecoderApp'),states=check,table=sha(path)))
        write_csv(out/'wire.csv',rows);publish(out/'wire_identity.json',json.dumps(ids,indent=2)+'\n')
        return
    if a.action=='train':
        inputs=TRAIN;p0=native_table();h={n:load(w,n)[0].sum(axis=0) for n in inputs}
        fit0=fit(sum(h.values()),p0);frozen=out/'frozen.json';publish(frozen,json.dumps(fit0,separators=(',',':'))+'\n')
        rows,fs=evaluate(w,inputs,fit0,'development')
        for n in inputs:
            a1=fit(sum(v for k,v in h.items() if k!=n),p0);p1,f1=evaluate(w,[n],a1,'leave_one_out')
            rows.extend(p1);fs.extend(f1)
    else:
        inputs=a.names;frozen=a.frozen;rows,fs=evaluate(w,inputs,json.loads(frozen.read_text()),'heldout')
    write_csv(out/'points.csv',rows);write_csv(out/'families.csv',fs)
    publish(out/'identity.json',json.dumps(dict(inputs={n:sha(w/n/'identity.json') for n in inputs},frozen=sha(frozen)),indent=2)+'\n')


if __name__=='__main__':main()
