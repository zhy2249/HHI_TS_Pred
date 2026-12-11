#!/usr/bin/env python3
"""Replay two frozen Current streams, retaining only bounded state counts and witnesses."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from ts_r20_group_replay import ROOT, build_reader, insert
from ts_r20_results import read_arm, publish, write_csv
from ts_r20_window import WINDOWS, sha
from check_bugfix_anchor import check_log


def diagnostic(out,build):
    fname=ROOT/'source/Lib/DecoderLib/CABACReader.cpp'
    source=fname.read_text()
    tu=source.index('void CABACReader::residual_codingTS(')
    fn=source.index('void CABACReader::residual_coding_subblockTS(')
    head,outer,body=source[:tu],source[tu:fn],source[fn:]
    tail=body.index('\n}\n')
    body,end=body[:tail],body[tail:]
    include=f'#include "{ROOT}/scripts/ts_r21_cap_probe.h"\n'
    outer=insert(outer,'  for (int subSetId', '''  TsParityCap::capture.begin(tu.cu->slice->m_poc,int(compID),
      !tu.cu->slice->m_sps->m_tsIntervalRank && cctx.bdpcm()==BdpcmMode::NONE && cctx.maxLog2TrDRange()==15);
''')
    outer=insert(outer,'  TsAudit::end(tu,compID,getCtx());','  TsParityCap::capture.finish();\n')
    body=insert(body,'  int lastScanPosPass1 = -1;', '''  std::array<int, 1 << MLS_CG_SIZE> prices{}, parity{};
  prices.fill(-1);
''')
    body=insert(body,'        parFlag = m_binDecoder.decodeBin(cctx.parityCtxIdAbsTS());', '''        const auto pre = getCtx().getFracBitsAcess().getFracBitsArray(cctx.parityCtxIdAbsTS());
''')
    body=insert(body,'        DTRACE(g_trace_ctx, D_SYNTAX_RESI, "ts_par_flag()', '''        prices[nextSigPos-firstSigPos] = pre.intBits[parFlag];
        parity[nextSigPos-firstSigPos] = int(parFlag);
''')
    third=body.index('//===== 3rd PASS')
    first,third=body[:third],body[third:]
    third=insert(third,'    if(cctx.tsR15Active())','    const int rankBeforeInverse=int(tcoeff);\n')
    close='\n    }\n  }\n\n  //===== set final coefficents'
    if third.count(close)!=1: raise ValueError('third-pass hook moved')
    third=third.replace(close,'''
    }
#if JVET_BJUT_TS_FIXED_PREDICTOR
    if (TsParityCap::capture.active && prices[scanPos-firstSigPos]>=0)
    {
      int l,u; cctx.neighTS(l,u,scanPos,coeff);
      TsParityCap::capture.accept(std::abs(l),std::abs(u),int(tcoeff),rankBeforeInverse,
          parity[scanPos-firstSigPos],prices[scanPos-firstSigPos]);
    }
#endif
  }

  //===== set final coefficents''')
    build_reader(head+include+outer+first+third+end,build,out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=ROOT/'runs/ts_r20/windows')
    p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--sequences',nargs='+',choices=WINDOWS,default=['BasketballPass','BQSquare'])
    p.add_argument('--qp',type=int,default=27)
    args=p.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True)
    diagnostic(args.work.resolve(),args.build.resolve())
    binary=(args.work/'DecoderApp').resolve()
    sums, rows, identities=[],[],[]
    for seq in args.sequences:
        case=args.raw/f'{seq}_s{WINDOWS[seq][0]}_q{args.qp}'
        _,anchor=read_arm(case,'reference')
        log=args.work/f'{case.name}.log'
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        events_log=args.work/f'{case.name}.trace'
        with log.open('w') as f, events_log.open('w') as events:
            subprocess.run([str(binary),'-b',str(anchor/'stream.bin')],env=env,stdout=f,stderr=events,check=True)
        pocs,rd=check_log(anchor/'encode.log',32,False,False)
        if pocs!=check_log(log,32,True,True)[0]: raise ValueError('trace decoder MD5 mismatch')
        summary=[0]*6
        trace=[]
        for line in events_log.read_text().splitlines():
            if line.startswith('R21_CAP '):
                poc,c,*vals=map(int,line.split()[1:])
                if poc not in pocs or c not in (0,1,2) or len(vals)!=6: raise ValueError(line)
                rows.append(dict(sequence=seq,qp=args.qp,poc=poc,component=c,**dict(zip(('tus','changed_tus','bins','flips','all_frac','cap_frac'),vals))))
                summary=[a+b for a,b in zip(summary,vals)]
            if line.startswith('R21_TRACE '): trace.append(line.split(' ',1)[1])
        if not trace: raise ValueError('no parity trace')
        tp=args.work/f'{case.name}.txt'
        publish(tp,'\n'.join(trace)+'\n')
        result=subprocess.check_output(['lake','env','lean','--run','CheckR21.lean',str(tp.resolve())],cwd=ROOT/'lean',text=True).strip()
        bits=sum(int(v[0]) for v in rd.values())
        tus,changed,events,flips,allcost,cap=summary
        sums.append(dict(sequence=seq,qp=args.qp,start=WINDOWS[seq][0],frames=32,tus=tus,changed_tus=changed,
                         parity_bins=events,flips=flips,all_parity_bits=allcost/32768,cap_bits=cap/32768,
                         picture_bits=bits,cap_pct=100*cap/32768/bits))
        identities.append(dict(sequence=seq,qp=args.qp,stream=sha(anchor/'stream.bin'),decoder=sha(binary),trace=sha(tp),
                               lean=result,log=sha(log),events_log=sha(events_log),source=sha(args.work/'Reader.cpp'),probe=sha(ROOT/'scripts/ts_r21_cap_probe.h')))
    for name,data in [('points',sums),('pictures',rows)]:
        write_csv(args.out/f'{name}.csv',data)
    publish(args.out/'identity.json',json.dumps(identities,indent=2)+'\n')
    print(json.dumps(sums,indent=2))


if __name__=='__main__':
    main()
