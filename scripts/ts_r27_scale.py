#!/usr/bin/env python3
"""Replay TU-local odds and its substream-level fallback on retrained Current."""
import argparse,json,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha


def instrument_reader(src):
    outer=src.index('void CABACReader::residual_coding_coef('); fn=src.index('void CABACReader::residual_coding_subblock(')
    end=src.index('\n}\n',fn)
    head=src[outer:fn];body=src[fn:end]
    key='  cctx.setScanPosLast(tu.lastPos[compID]);';assert head.count(key)==1
    head=head.replace(key,'  TsR27::observed.begin(tu,compID);\n'+key)
    key='  tu.numPredAreaSigns[compID] = cctx.getNumPredAreaSigns();'
    if key not in head:
        key=next(l for l in head.splitlines() if l.strip().startswith('tu.numPredAreaSigns[compID]'))
    head=head.replace(key,'  TsR27::observed.end();\n'+key,1)
    key='      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);';assert body.count(key)==1
    body=body.replace(key,'''      const auto r27=TsR27::observed.enter(0,getCtx(),sigCtxId);
      sigFlag=m_binDecoder.decodeBin(sigCtxId);
      TsR27::observed.accept(0,r27,sigFlag);''')
    key='        gtX            = m_binDecoder.decodeBin(ctxId);';assert body.count(key)==1
    body=body.replace(key,'''        if(k==1)
        {
          const auto r27=TsR27::observed.enter(1,getCtx(),ctxId);
          gtX=m_binDecoder.decodeBin(ctxId);TsR27::observed.accept(1,r27,gtX);
        }
        else { gtX=m_binDecoder.decodeBin(ctxId); }''')
    return (src[:outer]+f'#define TS_RD_RECODE 1\n#include "{ROOT}/scripts/ts_wire_trace.h"\n#include "{ROOT}/scripts/ts_r27_probe.h"\n'
            +head+body+src[end:])


def main():
    from ts_wire_replay import build_probe,run_case
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',nargs='+',type=Path);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--decoder',type=Path);args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,ordinary='scale')
    rows=[];points=[];wire=[];ids=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');sig=rec['signature'];base={k:sig[k] for k in ('sequence','start','qp')}
        wire.extend(run_case(w,args.out,case,args.decoder.resolve() if args.decoder else None,
                             policies=(0,3,4,8,12,15),profile='scale'))
        _,rd=check_log(ref/'encode.log',32,False,False)
        log=w/case.name/'trace.log';current=[];samples=[]
        for line in log.read_text().splitlines():
            f=line.split()
            if f[0]=='R27_C':
                poc,comp,dq,kind,tus,repeat,n,ones,changed,a,inner,outer,oracle,var,cross,bias=map(int,f[1:])
                current.append(dict(**base,poc=poc,component=comp,dq=dq,kind=('sig','gt1')[kind],tus=tus,repeat=repeat,
                    n=n,ones=ones,changed=changed,anchor=a,inner=inner,outer=outer,oracle=oracle,variance=var,cross=cross,bias=bias))
            if f[0]=='R27_V':samples.append(' '.join(f[1:]))
        rows.extend(current)
        for period in ('all','after_first'):
            first=int(period=='after_first');bits=sum(int(v[0]) for i,v in rd.items() if i>=first)
            for kind in ('sig','gt1','both'):
                t=[x for x in current if x['poc']>=first and (kind=='both' or kind==x['kind'])]
                sums={k:sum(x[k] for x in t) for k in ('tus','repeat','n','ones','changed','anchor','inner','outer','oracle','variance','cross','bias')}
                points.append(dict(**base,period=period,kind=kind,**sums,picture_bits=bits,
                      inner_pct=100*(sums['inner']-sums['anchor'])/32768/bits,
                      outer_pct=100*(sums['outer']-sums['anchor'])/32768/bits,
                      lag_drift_ratio=sums['cross']/sums['variance'] if sums['variance'] else None))
        witness=w/case.name/'r27.txt';publish(witness,'\n'.join(samples)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckTUScale.lean',str(witness)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(**base,lean=lean,anchor=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),reader=sha(w/'Reader.cpp'),bin=sha(w/'Bin.cpp'),trace=sha(log)))
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points);write_csv(args.out/'wire.csv',wire)
    publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
