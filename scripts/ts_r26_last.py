#!/usr/bin/env python3
"""Counterfactual native J and exact fixed-decision entropy lengths for R26 with TS ablations."""
import argparse,json,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha


def instrument_reader(source):
    outer=source.index('void CABACReader::residual_coding_coef(')
    first=source.index('  cctx.setScanPosLast(tu.lastPos[compID]);',outer)
    fn=source.index('void CABACReader::residual_coding_subblock(')
    end=source.index('\n}\n',fn)
    before=(source[:outer]+f'#define TS_RD_RECODE 1\n#include "{ROOT}/scripts/ts_wire_trace.h"\n'
        +f'#include "{ROOT}/scripts/ts_r26_last_probe.h"\n'+source[outer:first]
        +'  TsR26::observed.begin(tu,compID);\n'+source[first:fn])
    body=source[fn:end]
    line='        gtX            = m_binDecoder.decodeBin(ctxId);'
    if body.count(line)!=1:raise ValueError('native last-amplitude tree changed')
    body=body.replace(line,'''        if(nextSigPos==cctx.scanPosLast())
        {
          const bool single=nextSigPos==0;
          const auto probe=TsR26::observed.enter(getCtx(),ctxId,single,k,ctxOff);
          gtX=m_binDecoder.decodeBin(ctxId);
          TsR26::observed.accept(probe,gtX,single,k);
        }
        else { gtX=m_binDecoder.decodeBin(ctxId); }''')
    return before+body+source[end:]


def main():
    from ts_wire_replay import build_probe,run_case
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',type=Path,nargs='+');p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--decoder',type=Path)
    args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,ordinary=True)
    rows=[];totals=[];wire=[];ids=[]
    for case in args.cases:
        info,ref=read_arm(case.resolve(),'reference');sig=info['signature']
        base={k:sig[k] for k in ('sequence','start','qp')}
        wire.extend(run_case(w,args.out,case,args.decoder.resolve() if args.decoder else None,policies=(0,3,4,7)))
        _,rd=check_log(ref/'encode.log',32,False,False)
        log=w/case.name/'trace.log';current=[];samples=[]
        for line in log.read_text().splitlines():
            f=line.split()
            if f[0]=='R26_C':
                poc,comp,dq,k,single,n,ones,changed,a,c,m,pa,pc,pm,sat=map(int,f[1:])
                current.append(dict(**base,poc=poc,component=comp,dq=dq,k=k,singleton=single,bins=n,ones=ones,changed=changed,
                                    anchor=a,child=c,mix=m,parent_probability=pa,child_probability=pc,mix_probability=pm,saturated=sat))
            if f[0]=='R26_V':samples.append(' '.join(f[1:]))
        rows.extend(current)
        for period in ('all','after_first'):
            first=int(period=='after_first')
            bits=sum(int(v[0]) for i,v in rd.items() if i>=first)
            sel=[x for x in current if x['poc']>=first]
            sums={k:sum(x[k] for x in sel) for k in ('bins','ones','changed','anchor','child','mix','saturated')}
            regret=[]
            for poc in rd:
                sr=[x for x in sel if x['poc']==poc]
                a,c,m=[sum(x[k] for x in sr)/32768 for k in ('anchor','child','mix')]
                if sr:regret.append(m-min(a,c))
            totals.append(dict(**base,period=period,**sums,picture_bits=bits,child_pct=100*(sums['child']-sums['anchor'])/32768/bits,
                               mix_pct=100*(sums['mix']-sums['anchor'])/32768/bits,maximum_observed_regret_bits=max(regret,default=0)))
        path=w/case.name/'r26.txt';publish(path,'\n'.join(samples)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckLastMagnitude.lean',str(path)],cwd=ROOT/'lean',text=True).strip() if samples else 'no events'
        ids.append(dict(**base,lean=lean,stream=sha(ref/'stream.bin'),probe=sha(w/'DecoderApp'),reader=sha(w/'Reader.cpp'),
                        bin=sha(w/'Bin.cpp'),trace=sha(log)))
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',totals);write_csv(args.out/'wire.csv',wire)
    publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
