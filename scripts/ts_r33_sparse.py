#!/usr/bin/env python3
"""Sparse native-leaf DC prices using the actual captured encoder lambda for each picture."""
import argparse,csv,json,os,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha
from ts_r31_report import arm
from ts_r32_boundary import build_probe as build_boundary


def build_probe(build,work):
    # Share the validated DecLib hook and native reconstruction/original access.
    build_boundary(build,work,observer='ts_r33_probe.h',namespace='TsR33')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',type=Path,nargs='+')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r24')
    args=p.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w);rows=[];plans=[];points=[];identities=[]
    for case in args.cases:
        ref,anchor=read_arm(case.resolve(),'reference');sig=ref['signature'];base={k:sig[k] for k in ('sequence','start','qp')}
        source=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
        if sha(source)!=sig['identity'][str(source)]:raise ValueError('original signature')
        lr,ew=arm(ROOT/'runs/ts_r31/windows'/case.name/'encode')
        if lr['identity']['reference']!=ref['outputs']['stream.bin']:raise ValueError('wrong native lambda source')
        lambdas=list(csv.DictReader((ew/'lambda.csv').open()))
        lt=w/f'{case.name}_lambda.txt';publish(lt,''.join(' '.join(r[k] for k in ('poc','Y','U','V'))+'\n' for r in sorted(lambdas,key=lambda x:int(x['poc']))))
        prices={int(r['poc']):[float.fromhex(r[k]) for k in 'YUV'] for r in lambdas}
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
                   TS_R13_DECODE_ORIGINAL=str(source),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']),
                   TS_R33_LAMBDA_TABLE=str(lt))
        log=w/f'{case.name}.log';trace=w/f'{case.name}.trace'
        with log.open('w') as f,trace.open('w') as e:subprocess.run([str(w/'DecoderApp'),'-b',str(anchor/'stream.bin')],env=env,stdout=f,stderr=e,check=True)
        pics,rd=check_log(anchor/'encode.log',32,False,False)
        if pics!=check_log(log,32,True,True)[0]:raise ValueError('anchor changed')
        cur=[];vv=[]
        for line in trace.read_text().splitlines():
            fields=line.split()
            if fields[0]=='R33_C':
                poc,c,scope,variable,n,used,amp,gap,maxabs,l,dist,score,oracle=map(int,fields[1:])
                if score!= -65536*dist-l*(amp+gap):raise ValueError('unattained sparse path')
                cur.append(dict(**base,poc=poc,component=c,scope=scope,variable=variable,leaves=n,used=used,amp_bits=amp,
                                gap_and_flags=gap,largest=maxabs,lambda_q16=l,delta_sse=dist,score=score,location_free_upper=oracle))
            if fields[0] in ('R33_D','R33_P'):vv.append(line[4:])
        if len(cur)!=32*3*2*3:raise ValueError('incomplete plans')
        rows.extend(cur);local=[]
        for poc in range(32):
            for scope in (1,2,3):
                for variable in (0,1):
                    a=[r for r in cur if (r['poc'],r['scope'],r['variable'])==(poc,scope,variable)]
                    if len(a)!=3:raise ValueError('missing component')
                    enabled=sum(r['score']/r['lambda_q16'] for r in a)>3
                    used=sum(r['used'] for r in a) if enabled else 0
                    bits=1+(3+sum(r['amp_bits']+r['gap_and_flags'] for r in a) if enabled else 0)
                    ds=[next(r['delta_sse'] for r in a if r['component']==c) if enabled else 0 for c in range(3)]
                    equiv=bits+sum(v/l for v,l in zip(ds,prices[poc]))
                    local.append(dict(**base,poc=poc,scope=scope,variable=variable,active=int(enabled),used=used,bits=bits,
                                      delta_Y=ds[0],delta_U=ds[1],delta_V=ds[2],J_equiv_bits=equiv,anchor_bits=int(rd[poc][0])))
        plans.extend(local)
        for phase in ('all','after_first'):
            for scope in (1,2,3):
                for variable in (0,1):
                    a=[r for r in local if r['scope']==scope and r['variable']==variable and r['poc']>=int(phase=='after_first')]
                    totals={k:sum(r[k] for r in a) for k in ('active','used','bits','delta_Y','delta_U','delta_V','J_equiv_bits','anchor_bits')}
                    points.append(dict(**base,period=phase,scope=scope,variable=variable,**totals,
                                      normalized_J_pct=100*totals['J_equiv_bits']/totals['anchor_bits']))
        sample=w/f'{case.name}.txt';publish(sample,'\n'.join(vv)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckSparseDC.lean',str(sample)],cwd=ROOT/'lean',text=True).strip()
        identities.append(dict(**base,lean=lean,anchor=sha(anchor/'stream.bin'),lambda_csv=sha(ew/'lambda.csv'),
                               decoder=sha(w/'DecoderApp'),trace=sha(trace)))
    write_csv(args.out/'components.csv',rows);write_csv(args.out/'pictures.csv',plans);write_csv(args.out/'points.csv',points)
    publish(args.out/'identity.json',json.dumps(identities,indent=2)+'\n')


if __name__=='__main__':main()
