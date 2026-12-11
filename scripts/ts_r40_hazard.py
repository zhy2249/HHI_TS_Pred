#!/usr/bin/env python3
"""Validate dependent inverse lattices against observed continuation bins and native arithmetic lengths."""
import argparse,csv,gzip,io,json,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha


def instrument_reader(src):
    outer=src.index('void CABACReader::residual_coding_coef(');fn=src.index('void CABACReader::residual_coding_subblock(')
    end=src.index('\n}\n',fn);head=src[outer:fn];body=src[fn:end]
    key='  cctx.setScanPosLast(tu.lastPos[compID]);';assert head.count(key)==1
    head=head.replace(key,key+'\n  TsR40::observed.begin(tu,compID);')
    key='        gtX            = m_binDecoder.decodeBin(ctxId);';assert body.count(key)==1
    body=body.replace(key,'        gtX=nextSigPos==cctx.scanPosLast()?m_binDecoder.decodeBin(ctxId):TsR40::observed.read(m_binDecoder,ctxId,state,k);')
    return src[:outer]+f'#define TS_RD_RECODE 1\n#include "{ROOT}/scripts/ts_wire_trace.h"\n#include "{ROOT}/scripts/ts_r40_probe.h"\n'+head+body+src[end:]


def main():
    from ts_wire_replay import build_probe,run_case
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',nargs='+',type=Path)
    p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--decoder',type=Path);args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,ordinary='dqhazard');rows=[];wire=[];points=[];ids=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');s=rec['signature'];base={k:s[k] for k in ('sequence','start','qp')}
        wire.extend(run_case(w,args.out,case,args.decoder.resolve() if args.decoder else None,policies=(0,3,4,7),profile='dqhazard'))
        _,rd=check_log(ref/'encode.log',32,False,False);trace=w/case.name/'trace.log';cur=[];hist=[];sample=[]
        for l in trace.read_text().splitlines():
            f=l.split()
            if f[0]=='R40_C':
                poc,c,dq,k,e,n,o,changed,a,b,m,pa,pb=map(int,f[1:])
                cur.append(dict(**base,poc=poc,component=c,dq=dq,k=k,odd=e,bins=n,ones=o,changed=changed,anchor=a,test=b,mix=m,parent_p=pa,proposed_p=pb))
            elif f[0]=='R40_H':hist.append(list(map(int,f[1:])))
            elif f[0]=='R40_V':sample.append(' '.join(f[1:]))
        if sum(x[-1]+x[-2] for x in hist)!=sum(v['bins'] for v in cur):raise ValueError('missing events')
        rows.extend(cur)
        for phase in ('all','after_first'):
            first=int(phase=='after_first');bits=sum(int(v[0]) for i,v in rd.items() if i>=first)
            for odd in (-1,0,1):
                a=[v for v in cur if v['k']==1 and v['poc']>=first and (odd<0 or odd==v['odd'])]
                sums={k:sum(v[k] for v in a) for k in ('bins','ones','changed','anchor','test','mix','parent_p','proposed_p')}
                points.append(dict(**base,period=phase,odd=odd,**sums,picture_bits=bits,
                    test_pct=100*(sums['test']-sums['anchor'])/32768/bits,mix_pct=100*(sums['mix']-sums['anchor'])/32768/bits))
        data=io.StringIO();writer=csv.writer(data,lineterminator='\n');writer.writerow(['family','k','state','index','zero','one']);writer.writerows(sorted(hist))
        hp=w/case.name/'dq.csv.gz';saved=gzip.compress(data.getvalue().encode(),mtime=0)
        if hp.exists() and hp.read_bytes()!=saved:raise ValueError('histogram changed')
        hp.write_bytes(saved);v=w/case.name/'r40.txt';publish(v,'\n'.join(sample)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckDQHazard.lean',str(v)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(**base,lean=lean,decoder=sha(w/'DecoderApp'),anchor=sha(ref/'stream.bin'),hist=sha(hp),trace=sha(trace)))
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points);write_csv(args.out/'wire.csv',wire)
    publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
