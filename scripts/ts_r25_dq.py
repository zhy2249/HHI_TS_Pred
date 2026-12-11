#!/usr/bin/env python3
"""Paired prices of ordinary DQ residual support at the last two positions."""
import argparse,json,os,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT, build_reader, insert
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha


def source_text(source):
    key='void CABACReader::residual_coding_subblock('
    fn=source.index(key);end=source.index('\n}\n',fn)
    head,body,tail=source[:fn],source[fn:end],source[end:]
    outer=head.index('void CABACReader::residual_coding_coef(')
    head=head[:outer]+f'#include "{ROOT}/scripts/ts_r25_dq_probe.h"\n'+head[outer:]
    key='  cctx.setScanPosLast(tu.lastPos[compID]);'
    head=insert(head,key,'  TsR25::observed.begin(tu,compID);\n')
    body=insert(body,'  for (; nextSigPos >= minSubPos', '''  TsR25::Trial r25;
  if(!isLast && cctx.isNotFirst()) { ++TsR25::observed.cell(cctx).groups; }
''')
    key='      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);'
    body=insert(body,key,'''      const bool r25Here=!isLast && cctx.isNotFirst() && !numNonZero &&
        inferSigPos==minSubPos && nextSigPos==minSubPos+1 && remRegBins>=MAX_REG_BINS+1;
      if(r25Here)r25.prepare(cctx,coeff,nextSigPos,state,stateTransTable,sigCtxId,getCtx());
''')
    body=body.replace(key,key+'\n      if(r25Here)r25.finish(cctx,coeff,sigFlag!=0);',1)
    body=insert(body,'  firstPosMode2   = nextSigPos;', '  CHECK(r25.pending,"Virtual end not reached despite budget certificate");\n')
    key='      cctx.sigCtxIdAbs(nextSigPos, coeff,'
    body=insert(body,key,'      r25.verify(cctx,nextSigPos,state,coeff,getCtx());\n')
    return head+body+tail


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',nargs='+',type=Path)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True)
    build_reader(source_text((ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()),args.build.resolve(),w)
    rows=[];points=[];identity=[]
    for case in args.cases:
        rec,anchor=read_arm(case.resolve(),'reference');sig=rec['signature'];base={k:sig[k] for k in ('sequence','start','qp')}
        log,trace=[w/f'{case.name}.{s}' for s in ('log','trace')]
        with log.open('w') as f,trace.open('w') as g:
            subprocess.run([str(w/'DecoderApp'),'-b',str(anchor/'stream.bin')],env={k:v for k,v in os.environ.items() if not k.startswith('TS_')},stdout=f,stderr=g,check=True)
        pics,rd=check_log(anchor/'encode.log',32,False,False)
        if pics!=check_log(log,32,True,True)[0]:raise ValueError('DQ readback')
        current=[];witnesses=[]
        for l in trace.read_text().splitlines():
            f=l.split()
            if f[0]=='R25_C':
                poc,comp,dq,nst,*cost=map(int,f[1:13])
                groups,events,ends,aliases,verified,a,full,center=cost
                if verified!=ends:raise ValueError('unverified terminal')
                exp=list(map(float,f[13:]))
                current.append(dict(**base,poc=poc,component=comp,dq=dq,nst=nst,groups=groups,events=events,terminal=ends,
                                    aliases=aliases,verified=verified,anchor=a,full=full,center=center,
                                    expected_anchor=exp[0],expected_full=exp[1],expected_center=exp[2]))
            if f[0]=='R25_V':witnesses.append(l.split(' ',1)[1])
        rows.extend(current)
        for phase in ('all','after_first'):
            start=int(phase=='after_first');t=[x for x in current if x['poc']>=start]
            sums={k:sum(x[k] for x in t) for k in ('groups','events','terminal','aliases','verified','anchor','full','center','expected_anchor','expected_full','expected_center')}
            bits=sum(int(v[0]) for i,v in rd.items() if i>=start)
            points.append(dict(**base,period=phase,**sums,picture_bits=bits,
                               full_pct=100*(sums['full']-sums['anchor'])/32768/bits,
                               center_pct=100*(sums['center']-sums['anchor'])/32768/bits))
        file=w/f'{case.name}.txt';publish(file,'\n'.join(witnesses)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckDQSupport.lean',str(file)],cwd=ROOT/'lean',text=True).strip() if witnesses else 'empty'
        identity.append(dict(**base,lean=lean,decoder=sha(w/'DecoderApp'),stream=sha(anchor/'stream.bin'),trace=sha(trace)))
    args.out.mkdir(parents=True,exist_ok=True)
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points)
    publish(args.out/'identity.json',json.dumps(identity,indent=2)+'\n')


if __name__=='__main__':main()
