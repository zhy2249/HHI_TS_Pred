#!/usr/bin/env python3
"""Price optimal shared spatial DC regions with original-paired lambdas."""
import argparse,csv,json,os,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha
from ts_r31_report import arm
from ts_r32_boundary import build_probe


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',nargs='+',type=Path)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r24')
    args=p.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,observer='ts_r36_probe.h',namespace='TsR36')
    points=[];rows=[];pictures=[];ids=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');sig=rec['signature'];base={k:sig[k] for k in ('sequence','qp','start')}
        source=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
        if sha(source)!=sig['identity'][str(source)]:raise ValueError('source identity')
        enc,ep=arm(ROOT/'runs/ts_r31/windows'/case.name/'encode')
        if enc['identity']['reference']!=rec['outputs']['stream.bin']:raise ValueError('different lambda anchor')
        lrows=list(csv.DictReader((ep/'lambda.csv').open()));lams={int(v['poc']):[float.fromhex(v[k]) for k in 'YUV'] for v in lrows}
        file=w/f'{case.name}_lambda.txt';publish(file,''.join(' '.join(r[k] for k in ('poc','Y','U','V'))+'\n' for r in sorted(lrows,key=lambda x:int(x['poc']))))
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')};env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',
           TS_R13_DECODE_MAX_POC='2147483647',TS_R13_DECODE_ORIGINAL=str(source),TS_R13_DECODE_ORIGINAL_BITS='8',
           TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']),TS_R33_LAMBDA_TABLE=str(file))
        log,trace=[w/f'{case.name}.{k}' for k in ('log','trace')]
        with log.open('w') as f,trace.open('w') as e:subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],env=env,stdout=f,stderr=e,check=True)
        pics,rd=check_log(ref/'encode.log',32,False,False)
        if pics!=check_log(log,32,True,True)[0]:raise ValueError('reference changed')
        cur=[]
        for ln in trace.read_text().splitlines():
            f=ln.split()
            if f[0]!='R36_C':continue
            poc,c,root,full,sites,bits,splits,leaves,plus,minus,pixels,dist,l=map(int,f[1:])
            if dist*65536+l*bits>l:raise ValueError('node more costly than zero')
            cur.append(dict(**base,poc=poc,component=c,root_only=root,full_magnitude=full,sites=sites,bits=bits,
                              splits=splits,leaves=leaves,plus=plus,minus=minus,pixels=pixels,delta_sse=dist,lambda_q16=l))
        if len(cur)!=384:raise ValueError('missing data')
        rows.extend(cur);local=[]
        for poc in range(32):
            for root in (0,1):
                for full in (0,1):
                    a=[v for v in cur if (v['poc'],v['root_only'],v['full_magnitude'])==(poc,root,full)]
                    eq=sum(v['bits']+v['delta_sse']/lams[poc][v['component']] for v in a)
                    on=eq<0
                    local.append(dict(**base,poc=poc,root_only=root,full_magnitude=full,active=int(on),
                         bits=1+(sum(v['bits'] for v in a) if on else 0),leaves=sum(v['leaves'] for v in a) if on else 0,
                         pixels=sum(v['pixels'] for v in a) if on else 0,J=1+min(0,eq),picture_bits=int(rd[poc][0]),
                         **{f'delta_{k}':next(v['delta_sse'] for v in a if v['component']==i) if on else 0 for i,k in enumerate('YUV')}))
        pictures.extend(local)
        for phase in ('all','after_first'):
            for root in (0,1):
                for full in (0,1):
                    a=[v for v in local if v['poc']>=int(phase=='after_first') and v['root_only']==root and v['full_magnitude']==full]
                    sums={k:sum(v[k] for v in a) for k in ('active','bits','leaves','pixels','J','picture_bits','delta_Y','delta_U','delta_V')}
                    points.append(dict(**base,period=phase,root_only=root,full_magnitude=full,**sums,normalized_J_pct=100*sums['J']/sums['picture_bits']))
        ids.append(dict(**base,source=sha(source),stream=sha(ref/'stream.bin'),probe=sha(w/'DecoderApp'),trace=sha(trace),lambda_csv=sha(ep/'lambda.csv')))
    write_csv(args.out/'components.csv',rows);write_csv(args.out/'pictures.csv',pictures);write_csv(args.out/'points.csv',points)
    publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
