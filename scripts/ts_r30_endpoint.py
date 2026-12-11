#!/usr/bin/env python3
"""Check the joint endpoint probability and exact native byte counts."""
import argparse,csv,gzip,io,json,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha


def instrument_reader(src):
    name='int CABACReader::last_sig_coeff(';fn=src.index(name);end=src.index('\n}\n',fn)
    body=src[fn:end]
    key='  unsigned posLastX = 0, posLastY = 0;';assert body.count(key)==1
    body=body.replace(key,'  TsR30::observed.begin(tu,compID);\n'+key)
    key='if (!m_binDecoder.decodeBin(cctx.lastYCtxId(posLastY)))';assert body.count(key)==1
    body=body.replace(key,'if (!TsR30::observed.read(m_binDecoder,cctx.lastYCtxId(posLastY),posLastX,posLastY,maxLastPosX))')
    return src[:fn]+f'#define TS_RD_RECODE 1\n#include "{ROOT}/scripts/ts_wire_trace.h"\n#include "{ROOT}/scripts/ts_r30_endpoint_probe.h"\n'+body+src[end:]


def main():
    from ts_wire_replay import build_probe,run_case
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',nargs='+',type=Path);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--decoder',type=Path);args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,ordinary='endpoint')
    rows=[];points=[];wire=[];ids=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');s=rec['signature'];base={k:s[k] for k in ('sequence','start','qp')}
        wire.extend(run_case(w,args.out,case,args.decoder.resolve() if args.decoder else None,
                             policies=(0,3,4,7),profile='endpoint'))
        _,rd=check_log(ref/'encode.log',32,False,False)
        trace=w/case.name/'trace.log';cur=[];samples=[];hist=[]
        for line in trace.read_text().splitlines():
            f=line.split()
            if f[0]=='R30_C':
                poc,c,rev,k,cat,n,ones,changed,a,child,m,prob=map(int,f[1:])
                cur.append(dict(**base,poc=poc,component=c,reverse=rev,k=k,category=cat,bins=n,ones=ones,changed=changed,
                           anchor=a,child=child,mix=m,sum_p=prob))
            elif f[0]=='R30_H':hist.append(list(map(int,f[1:])))
            elif f[0]=='R30_V':samples.append(' '.join(f[1:]))
        if sum(h[-2]+h[-1] for h in hist)!=sum(x['bins'] for x in cur):raise ValueError('histogram population')
        rows.extend(cur)
        for phase in ('all','after_first'):
            first=int(phase=='after_first')
            sub=[r for r in cur if r['poc']>=first];bits=sum(int(v[0]) for i,v in rd.items() if i>=first)
            sums={k:sum(r[k] for r in sub) for k in ('bins','ones','changed','anchor','child','mix','sum_p')}
            points.append(dict(**base,period=phase,**sums,picture_bits=bits,
                 child_pct=100*(sums['child']-sums['anchor'])/32768/bits,mix_pct=100*(sums['mix']-sums['anchor'])/32768/bits))
        raw=io.StringIO();cw=csv.writer(raw,lineterminator='\n');cw.writerow(['id','k','category','index','zero','one']);cw.writerows(sorted(hist))
        hp=w/case.name/'endpoint.csv.gz';b=gzip.compress(raw.getvalue().encode(),mtime=0)
        if hp.exists() and hp.read_bytes()!=b:raise ValueError('changed endpoint histogram')
        hp.write_bytes(b)
        wp=w/case.name/'r30.txt';publish(wp,'\n'.join(samples)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckEndpoint.lean',str(wp)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(**base,lean=lean,anchor=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),
                        hist=sha(hp),trace=sha(trace),reader=sha(w/'Reader.cpp'),bin=sha(w/'Bin.cpp')))
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points);write_csv(args.out/'wire.csv',wire)
    publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
