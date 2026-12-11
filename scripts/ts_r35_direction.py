#!/usr/bin/env python3
"""Fit the legal picture-side directional innovation tree to exact native integer SSE curves."""
import argparse,csv,json,math,os,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha
from ts_r31_report import arm
from ts_r32_boundary import build_probe
from ts_r34_innovation import KS, sign_bits


def tree(bands,price,can_split,root=0):
    n=len(bands)
    costs=[sum(row[i] for row in bands) for i in range(33)]
    k=min(KS,key=lambda v:(65536*costs[v+16]+price*sign_bits(v),abs(v),v))
    flag=int(can_split and n>1)
    leaf=(costs[k+16],sign_bits(k)+flag,str(k))
    if not flag:return leaf
    mid=n//2
    a=tree(bands[:mid],price,True,root);b=tree(bands[mid:],price,True,root+mid)
    split=(a[0]+b[0],1+a[1]+b[1],f'({a[2]},{b[2]})')
    return split if 65536*split[0]+price*split[1] < 65536*leaf[0]+price*leaf[1] else leaf


def run(case,w):
    rec,ref=read_arm(case.resolve(),'reference');s=rec['signature'];base={k:s[k] for k in ('sequence','start','qp')}
    source=next(Path(k) for k in s['identity'] if k.endswith('.yuv'))
    if sha(source)!=s['identity'][str(source)]:raise ValueError('original signature')
    _,r31=arm(ROOT/'runs/ts_r31/windows'/case.name/'decode')
    orig={(int(r['poc']),int(r['component'])):int(r['sse']) for r in csv.DictReader((r31/'frames.csv').open())}
    lp=ROOT/'runs/ts_r31/windows'/case.name/'encode';prices={}
    if (lp/'ok.json').exists():
        lr,ew=arm(lp)
        if lr['identity']['reference']!=rec['outputs']['stream.bin']:raise ValueError('wrong lambda')
        prices={int(r['poc']):[float.fromhex(r[k]) for k in 'YUV'] for r in csv.DictReader((ew/'lambda.csv').open())}
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
               TS_R13_DECODE_ORIGINAL=str(source),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(s['start']))
    log,trace=[w/f'{case.name}.{k}' for k in ('log','trace')]
    with log.open('w') as f,trace.open('w') as e:subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],env=env,stdout=f,stderr=e,check=True)
    pics,rd=check_log(ref/'encode.log',32,False,False)
    if pics!=check_log(log,32,True,True)[0]:raise ValueError('readback mismatch')
    samples=[];obs={};bitdepth={};moments=[]
    for line in trace.read_text().splitlines():
        f=line.split()
        if f[0]=='R35_F':
            poc,c,bd,covered,sse=map(int,f[1:])
            if orig[poc,c]!=sse:raise ValueError('wrong original SSE')
            bitdepth[poc,c]=bd
        elif f[0]=='R35_C':
            poc,c,feature,cls,band,n,energy,cov,*ds=map(int,f[1:])
            if len(ds)!=33 or ds[16]!=0:raise ValueError('invalid band')
            obs[poc,c,feature,cls,band]=ds
            moments.append(dict(**base,poc=poc,component=c,feature=feature,cls=cls,band=band,n=n,energy=energy,cov=cov))
        elif f[0]=='R35_V':samples.append(' '.join(f[1:]))
    if len(bitdepth)!=96:raise ValueError('missing frame population')
    rows=[];zero=[0]*33
    for poc in range(32):
        for f in (0,1):
            modes={}
            for mode in ('flat','tree','split'):
                payload=0;deltas=[];codes=[]
                for c in range(3):
                    count=bitdepth[poc,c]+f
                    price=math.floor(65536*prices[poc][c]+0.5) if prices else 0
                    curves=[[obs.get((poc,c,f,g,i),zero) for i in range(count)] for g in (0,1)]
                    groups=curves if mode=='split' else [[[a+b for a,b in zip(v,z)] for v,z in zip(*curves)]]
                    ds=0
                    for g in groups:
                        change,bits,code=tree(g,price,mode!='flat')
                        ds+=change;payload+=bits;codes.append(code)
                    deltas.append(ds)
                j=payload+sum(d/l for d,l in zip(deltas,prices[poc])) if prices else None
                modes[mode]=(j,payload,deltas,codes)
            if prices:
                chosen=min(('tree','split'),key=lambda m:modes[m][0])
            else:
                chosen=min(('tree','split'),key=lambda m:sum(modes[m][2]))
            j,payload,dd,cc=modes[chosen]
            modes['choose']=(j+1 if prices else None,payload+1,dd,[chosen]+cc)
            for mode,(j,payload,ds,codes) in modes.items():
                active=(j<0) if prices else None
                rows.append(dict(**base,poc=poc,feature=('filters','curvature')[f],mode=mode,active=active,
                       signal=(1+(payload if active else 0)) if prices else None,J=(1+min(0,j)) if prices else None,
                       continuous_input_bits=int(rd[poc][0]),table=';'.join(codes),
                       **{f'anchor_{k}':orig[poc,i] for i,k in enumerate('YUV')},
                       **{f'choice_{k}':ds[i] for i,k in enumerate('YUV')},
                       **{f'delta_{k}':(ds[i] if active else 0) if prices else None for i,k in enumerate('YUV')}))
    wp=w/f'{case.name}.txt';publish(wp,'\n'.join(samples)+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckDirectional.lean',str(wp)],cwd=ROOT/'lean',text=True).strip()
    return rows,moments,dict(**base,lean=lean,anchor=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),trace=sha(trace),
                            lambda_receipt=sha(lp/'ok.json') if prices else None)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',type=Path,nargs='+')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r24')
    args=p.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,observer='ts_r35_probe.h',namespace='TsR35');rows=[];points=[];identity=[]
    for case in args.cases:
        r,m,q=run(case,w);rows.extend(r);identity.append(q)
        write_csv(w/f'{case.name}_moments.csv',m)
        for period in ('all','after_first'):
            for f in ('filters','curvature'):
                for mode in ('flat','tree','split','choose'):
                    a=[v for v in r if v['poc']>=int(period=='after_first') and v['feature']==f and v['mode']==mode]
                    has=q['lambda_receipt'] is not None
                    bits=sum(v['continuous_input_bits'] for v in a)
                    points.append(dict(case=case.name,period=period,feature=f,mode=mode,has_lambda=has,anchor_bits=bits,
                         active=sum(v['active'] for v in a) if has else None,signal=sum(v['signal'] for v in a) if has else None,
                         normalized_J_pct=100*sum(v['J'] for v in a)/bits if has else None,
                         **{f'choice_sse_pct_{k}':100*sum(v['choice_'+k] for v in a)/sum(v['anchor_'+k] for v in a) for k in 'YUV'}))
    write_csv(args.out/'points.csv',points);write_csv(args.out/'pictures.csv',rows)
    publish(args.out/'identity.json',json.dumps(identity,indent=2)+'\n')


if __name__=='__main__':main()
