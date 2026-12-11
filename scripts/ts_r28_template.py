#!/usr/bin/env python3
"""Evaluate the causal six-way native template split and preserve bounded calibration histograms."""
import argparse,csv,gzip,io,json,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha


def instrument_reader(src):
    outer=src.index('void CABACReader::residual_coding_coef(');fn=src.index('void CABACReader::residual_coding_subblock(')
    end=src.index('\n}\n',fn);head=src[outer:fn];body=src[fn:end]
    k='  cctx.setScanPosLast(tu.lastPos[compID]);';assert head.count(k)==1
    head=head.replace(k,'  TsR28::observed.begin(tu,compID);\n'+k)
    k='    unsigned sigFlag = ';assert body.count(k)==1
    body=body.replace(k,'''    TsR28::Template local;
    if(nextSigPos!=cctx.scanPosLast())local=TsR28::read(cctx,coeff,nextSigPos);
'''+k)
    k='      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);';assert body.count(k)==1
    body=body.replace(k,'''      const auto t=TsR28::observed.enter(0,sigCtxId,getCtx(),local);
      sigFlag=m_binDecoder.decodeBin(sigCtxId);TsR28::observed.accept(0,t,sigFlag,local);''')
    k='        gtX            = m_binDecoder.decodeBin(ctxId);';assert body.count(k)==1
    body=body.replace(k,'''        if(nextSigPos!=cctx.scanPosLast())
        {
          const auto t=TsR28::observed.enter(1,ctxId,getCtx(),local);
          gtX=m_binDecoder.decodeBin(ctxId);TsR28::observed.accept(1,t,gtX,local);
        }
        else { gtX=m_binDecoder.decodeBin(ctxId); }''')
    return (src[:outer]+f'#define TS_RD_RECODE 1\n#include "{ROOT}/scripts/ts_wire_trace.h"\n#include "{ROOT}/scripts/ts_r28_probe.h"\n'
            +head+body+src[end:])


def main():
    from ts_wire_replay import build_probe,run_case
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',nargs='+',type=Path);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--decoder',type=Path);args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,ordinary='hurdle')
    rows=[];points=[];wire=[];ids=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');s=rec['signature'];base={k:s[k] for k in ('sequence','start','qp')}
        wire.extend(run_case(w,args.out,case,args.decoder.resolve() if args.decoder else None,
                             policies=(0,3,4,8,12,15),profile='hurdle'))
        _,rd=check_log(ref/'encode.log',32,False,False)
        trace=w/case.name/'trace.log';current=[];samples=[];hist=[];population=0
        for line in trace.read_text().splitlines():
            f=line.split()
            if f[0]=='R28_C':
                poc,c,dq,kind,nz,n,ones,changed,a,child,m,prob=map(int,f[1:])
                current.append(dict(**base,poc=poc,component=c,dq=dq,kind=('sig','greater')[kind],nz=nz,
                     bins=n,ones=ones,changed=changed,anchor=a,child=child,mix=m,sum_p=prob))
            if f[0]=='R28_H':
                h=list(map(int,f[1:]));population+=h[4]+h[5];hist.append(h)
            if f[0]=='R28_V':samples.append(' '.join(f[1:]))
        if population!=sum(x['bins'] for x in current):raise ValueError('incomplete histogram')
        if not current:raise ValueError('no native template events')
        rows.extend(current)
        for period in ('all','after_first'):
            first=int(period=='after_first');bits=sum(int(v[0]) for i,v in rd.items() if i>=first)
            for kind in ('sig','greater','both'):
                sel=[x for x in current if x['poc']>=first and (kind=='both' or x['kind']==kind)]
                sums={k:sum(x[k] for x in sel) for k in ('bins','ones','changed','anchor','child','mix','sum_p')}
                points.append(dict(**base,kind=kind,period=period,**sums,picture_bits=bits,
                                child_pct=100*(sums['child']-sums['anchor'])/32768/bits,
                                mix_pct=100*(sums['mix']-sums['anchor'])/32768/bits))
        data=io.StringIO();writer=csv.writer(data,lineterminator='\n');writer.writerow(['family','coarse','nz','index','zero','one'])
        writer.writerows(sorted(hist));hp=w/case.name/'hist.csv.gz';packed=gzip.compress(data.getvalue().encode(),mtime=0)
        if hp.exists() and hp.read_bytes()!=packed:raise ValueError('histogram identity changed')
        hp.write_bytes(packed)
        path=w/case.name/'r28.txt';publish(path,'\n'.join(samples)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckHurdle.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(**base,lean=lean,anchor=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),template_hist=sha(hp),
                        histogram_bytes=hp.stat().st_size,events=population,trace=sha(trace),reader=sha(w/'Reader.cpp'),bin=sha(w/'Bin.cpp')))
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points);write_csv(args.out/'wire.csv',wire)
    publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
