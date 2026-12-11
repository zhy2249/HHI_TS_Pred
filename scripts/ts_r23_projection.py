#!/usr/bin/env python3
"""Evaluate the frozen nonempty-support distribution on original decoded decisions."""
import argparse
import json
import os
from pathlib import Path
import subprocess

from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT, build_reader, insert
from ts_r20_results import read_arm, write_csv, publish
from ts_r20_window import sha


def source_text(center=False,wire=False):
    path=ROOT/'source/Lib/DecoderLib/CABACReader.cpp'
    s=path.read_text()
    tu=s.index('void CABACReader::residual_codingTS(')
    fn=s.index('void CABACReader::residual_coding_subblockTS(')
    stop=s.index('\n}\n',fn)
    outer=s[tu:fn];body=s[fn:stop]
    outer=insert(outer,'  for (int subSetId', '  TsR23::begin(tu,compID,cctx,getCtx());\n')
    body=insert(body,'  bool sigGroup =', '''  const int groupIndex=cctx.minSubPos()>>cctx.log2CGSize();
  TsR23::group.check(groupIndex,cctx.sigGroupCtxId(true),getCtx());
''')
    body=insert(body,'  if (sigGroup)\n', '  TsR23::group.accept(groupIndex,sigGroup,0);\n')
    body=insert(body,'  const int inferSigPos', '  TsR23::beginCoeffs(cctx,coeff,getCtx());\n')
    body=insert(body,'    if (!sigFlag)\n','    TsR23::coeff.check(nextSigPos-firstSigPos,cctx.sigCtxIdAbsTS(nextSigPos,coeff),getCtx());\n')
    body=insert(body,'    if (sigFlag)\n','    TsR23::coeff.accept(nextSigPos-firstSigPos,sigFlag,1);\n')
    prefix='#define TS_R24_ODDS_CENTER 1\n' if center else ''
    if wire: prefix+=f'#define TS_RD_RECODE 1\n#include "{ROOT}/scripts/ts_wire_trace.h"\n'
    return s[:tu]+prefix+f'#include "{ROOT}/scripts/ts_r23_projection.h"\n'+outer+body+s[stop:]


def diagnostic(build,out,center=False):
    build_reader(source_text(center),build,out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--odds-center',action='store_true',help='frozen R24 minimax terminal tilt')
    p.add_argument('cases',nargs='+',type=Path)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');args=p.parse_args()
    work=args.work.resolve();work.mkdir(parents=True,exist_ok=True)
    diagnostic(args.build.resolve(),work,args.odds_center)
    rows=[];points=[];ids=[]
    for case in args.cases:
        record,anchor=read_arm(case.resolve(),'reference');sig=record['signature']
        base={k:sig[k] for k in ('sequence','start','qp')}
        log,trace=[work/f'{case.name}.{s}' for s in ('log','trace')]
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        with log.open('w') as f,trace.open('w') as g:
            subprocess.run([str(work/'DecoderApp'),'-b',str(anchor/'stream.bin')],env=env,stdout=f,stderr=g,check=True)
        pictures,rd=check_log(anchor/'encode.log',32,False,False)
        if pictures!=check_log(log,32,True,True)[0]:raise ValueError('projection changed decoded pictures')
        witnesses=[];current=[]
        for line in trace.read_text().splitlines():
            parts=line.split()
            if parts[0]=='R23_C':
                poc,comp,level,n,g,last,bins,changes,a,b=map(int,parts[1:11])
                expected,adjusted,normal,penalty=map(float,parts[11:])
                current.append(dict(**base,poc=poc,component=comp,scope=('groups','coefficients')[level],
                      size=n,segments=g,last=last,bins=bins,changed=changes,anchor=a,test=b,expected_last=expected,
                      proposed_last=adjusted,normalization_bits=normal,terminal_bits=penalty))
            elif parts[0]=='R23_V':
                witnesses.append(' '.join(parts[1:]))
        rows.extend(current)
        for period in ('all','after_first'):
            minimum=int(period=='after_first')
            bits=sum(int(v[0]) for k,v in rd.items() if k>=minimum)
            for scope in ('groups','coefficients','both'):
                t=[x for x in current if x['poc']>=minimum and (scope=='both' or scope==x['scope'])]
                sums={k:sum(x[k] for x in t) for k in ('segments','last','expected_last','proposed_last','bins','changed','anchor','test','normalization_bits','terminal_bits')}
                saved=(sums['anchor']-sums['test'])/32768
                points.append(dict(**base,period=period,scope=scope,**sums,saved_bits=saved,picture_bits=bits,
                                   delta_pct=-100*saved/bits))
        wp=work/f'{case.name}.txt';publish(wp,'\n'.join(witnesses)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckNonempty.lean',str(wp),('center' if args.odds_center else 'full')],cwd=ROOT/'lean',text=True).strip() if witnesses else 'no eligible prefix'
        ids.append(dict(**base,method='R24' if args.odds_center else 'R23',stream=sha(anchor/'stream.bin'),binary=sha(work/'DecoderApp'),source=sha(work/'Reader.cpp'),trace=sha(trace),lean=lean))
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    if rows:write_csv(out/'pictures.csv',rows)
    write_csv(out/'points.csv',points)
    publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
