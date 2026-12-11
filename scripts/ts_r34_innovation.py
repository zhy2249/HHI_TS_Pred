#!/usr/bin/env python3
"""Compute exact native rounded innovation curves and price the signalled picture parameters."""
import argparse,csv,json,math,os,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import sha
from ts_r31_report import arm
from ts_r32_boundary import build_probe

KS=range(-16,17)
def sign_bits(k):
    return 1+2*((2*abs(k)-int(k>0)+1).bit_length()-1)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',type=Path,nargs='+')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r24')
    args=p.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w,observer='ts_r34_probe.h',namespace='TsR34')
    curves=[];pictures=[];points=[];identities=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');s=rec['signature'];base={k:s[k] for k in ('sequence','start','qp')}
        source=next(Path(k) for k in s['identity'] if k.endswith('.yuv'))
        if sha(source)!=s['identity'][str(source)]:raise ValueError('original identity')
        _,r31=arm(ROOT/'runs/ts_r31/windows'/case.name/'decode')
        orig={(int(r['poc']),int(r['component'])):int(r['sse']) for r in csv.DictReader((r31/'frames.csv').open())}
        encoder=ROOT/'runs/ts_r31/windows'/case.name/'encode';ls={}
        if (encoder/'ok.json').exists():
            lr,ew=arm(encoder)
            if lr['identity']['reference']!=rec['outputs']['stream.bin']:raise ValueError('lambda identity')
            ls={int(r['poc']):[float.fromhex(r[k]) for k in 'YUV'] for r in csv.DictReader((ew/'lambda.csv').open())}
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
                   TS_R13_DECODE_ORIGINAL=str(source),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(s['start']))
        log,trace=[w/f'{case.name}.{k}' for k in ('log','trace')]
        with log.open('w') as f,trace.open('w') as e:subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],env=env,stdout=f,stderr=e,check=True)
        pics,rd=check_log(ref/'encode.log',32,False,False)
        if pics!=check_log(log,32,True,True)[0]:raise ValueError('Current readback')
        samples=[];fr={};observed={}
        for l in trace.read_text().splitlines():
            f=l.split()
            if f[0]=='R34_F':
                poc,c,width,height,sse,missing,prehash=map(int,f[1:])
                if orig[poc,c]!=sse:raise ValueError('wrong source/SSE')
                fr[poc,c]=prehash
            elif f[0]=='R34_C':
                poc,c,k,n,used,sse,energy,corr,*ds=map(int,f[1:])
                if len(ds)!=33 or ds[16]:raise ValueError('invalid offset curve')
                observed[poc,c,k]=ds
                curves.append(dict(**base,poc=poc,component=c,kind=k,n=n,nonzero=used,sse=sse,energy=energy,
                                   cov=corr,continuous_gamma=corr/energy if energy else None,**{f'k{i}':v for i,v in zip(KS,ds)}))
            elif f[0]=='R34_V':samples.append(' '.join(f[1:]))
        if len(fr)!=96 or len(observed)!=288:raise ValueError('incomplete populations')
        local=[]
        for poc in range(32):
            for strategy,groups in [('all',((0,1,2),)),('coded',((1,),)),('zero',((0,),)),('ts',((2,),)),('cbf',((0,),(1,2))),('split',((0,),(1,),(2,)))]:
                cost=0;unpriced=[];dist=[];coeff=[]
                for c in range(3):
                    d0=d1=0
                    for group in groups:
                        ds=[sum(observed[poc,c,k][i] for k in group) for i in range(33)]
                        d0+=min(ds)
                        if ls:
                            q=math.floor(ls[poc][c]*65536+0.5)
                            k=min(KS,key=lambda v:(65536*ds[v+16]+q*sign_bits(v),abs(v),v))
                            d1+=ds[k+16];cost+=sign_bits(k);coeff.append(str(k))
                    unpriced.append(d0);dist.append(d1)
                on=(cost+sum(d/l for d,l in zip(dist,ls[poc]))<0) if ls else None
                bits=(1+(cost if on else 0)) if ls else None
                applied=[d if on else 0 for d in dist]
                j=bits+sum(d/l for d,l in zip(applied,ls[poc])) if ls else None
                local.append(dict(**base,poc=poc,strategy=strategy,anchor_bits=int(rd[poc][0]),active=on,bits=bits,J=j,
                      coeffs='/'.join(coeff),**{f'anchor_{k}':orig[poc,i] for i,k in enumerate('YUV')},
                      **{f'free_{k}':unpriced[i] for i,k in enumerate('YUV')},**{f'delta_{k}':applied[i] if ls else None for i,k in enumerate('YUV')}))
        pictures.extend(local)
        for phase in ('all','after_first'):
            for strategy in ('all','coded','zero','ts','cbf','split'):
                a=[v for v in local if v['strategy']==strategy and v['poc']>=int(phase=='after_first')]
                pb=sum(v['anchor_bits'] for v in a)
                points.append(dict(**base,period=phase,strategy=strategy,native_lambda=bool(ls),picture_bits=pb,
                    actual_J_bits=sum(v['J'] for v in a) if ls else None,normalized_J_pct=100*sum(v['J'] for v in a)/pb if ls else None,
                    active=sum(v['active'] for v in a) if ls else None,signal_bits=sum(v['bits'] for v in a) if ls else None,
                    **{f'free_sse_pct_{k}':100*sum(v['free_'+k] for v in a)/sum(v['anchor_'+k] for v in a) for k in 'YUV'}))
        path=w/f'{case.name}.txt';publish(path,'\n'.join(samples)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckInnovation.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
        identities.append(dict(**base,anchor=sha(ref/'stream.bin'),probe=sha(w/'DecoderApp'),trace=sha(trace),lean=lean,
                               lambda_receipt=sha(encoder/'ok.json') if ls else None))
    write_csv(args.out/'curves.csv',curves);write_csv(args.out/'pictures.csv',pictures);write_csv(args.out/'points.csv',points)
    publish(args.out/'identity.json',json.dumps(identities,indent=2)+'\n')


if __name__=='__main__':main()
