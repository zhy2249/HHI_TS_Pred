#!/usr/bin/env python3
"""Evaluate true finite-input-lattice reconstruction, with real native lambda where captured."""
import argparse,csv,json,math,os,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import sha
from ts_r31_report import arm
from ts_r32_boundary import build_probe


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',type=Path,nargs='+');p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r24');args=p.parse_args()
    work=args.work.resolve();work.mkdir(exist_ok=True,parents=True);args.out.mkdir(exist_ok=True,parents=True)
    build_probe(args.build.resolve(),work,observer='ts_r37_probe.h',namespace='TsR37')
    rows=[];points=[];curves=[];identities=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');s=rec['signature'];base={k:s[k] for k in ('sequence','start','qp')}
        source=next(Path(k) for k in s['identity'] if k.endswith('.yuv'))
        if sha(source)!=s['identity'][str(source)]:raise ValueError('source hash')
        _,d=arm(ROOT/'runs/ts_r31/windows'/case.name/'decode')
        truth={(int(v['poc']),int(v['component'])):int(v['sse']) for v in csv.DictReader((d/'frames.csv').open())}
        enc=ROOT/'runs/ts_r31/windows'/case.name/'encode';lams={}
        if (enc/'ok.json').exists():
            er,ep=arm(enc)
            if er['identity']['reference']!=rec['outputs']['stream.bin']:raise ValueError('wrong lambda')
            lams={int(v['poc']):[float.fromhex(v[k]) for k in 'YUV'] for v in csv.DictReader((ep/'lambda.csv').open())}
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',TS_R13_DECODE_ORIGINAL=str(source),
                   TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(s['start']))
        log,trace=[work/f'{case.name}.{k}' for k in ('log','trace')]
        with log.open('w') as f,trace.open('w') as e:subprocess.run([str(work/'DecoderApp'),'-b',str(ref/'stream.bin')],env=env,stdout=f,stderr=e,check=True)
        pics,rd=check_log(ref/'encode.log',32,False,False)
        if check_log(log,32,True,True)[0]!=pics:raise ValueError('anchor changed')
        per={};limits={};samples=[]
        for line in trace.read_text().splitlines():
            a=line.split()
            if a[0]=='R37_F':
                poc,c,total,change,clipped=map(int,a[1:]);limits[poc,c]=change
                if total!=truth[poc,c] or change>0:raise ValueError('source range or SSE')
            elif a[0]=='R37_C':
                poc,c,cls,n,changed,cov,energy,*ds=map(int,a[1:])
                if len(ds)!=5 or ds[0]!=0:raise ValueError('curve')
                per[poc,c,cls]=ds;curves.append(dict(**base,poc=poc,component=c,cls=cls,n=n,movable=changed,cov=cov,energy=energy,
                                                     **{f'k{k}':v for k,v in enumerate(ds)}))
            elif a[0]=='R37_V':samples.append(' '.join(a[1:]))
        if len(limits)!=96 or len(per)!=480:raise ValueError('missing observations')
        local=[]
        for poc in range(32):
            for mode,groups in [('range',()),('phase',((4,),)),('consensus',((0,1,2,3),)),
                                ('confirmed',((1,3),)),('classes',((0,),(1,),(2,),(3,)))]:
                pay=0;dims=[];bounds=[];ks=[]
                for c in range(3):
                    d0=dn=limits[poc,c]
                    for gr in groups:
                        v=[sum(per[poc,c,g][k] for g in gr) for k in range(5)];dn+=min(v)
                        if lams:
                            price=math.floor(lams[poc][c]*65536+0.5)
                            k=min(range(5),key=lambda k:(65536*v[k]+price*(2*((k+1).bit_length()-1)+1),k))
                            d0+=v[k];pay+=2*((k+1).bit_length()-1)+1;ks.append(k)
                    dims.append(d0);bounds.append(dn)
                # The range projection is implicit in the SPS and applies even with picture weighting off.
                if lams:
                    baseJ=sum(limits[poc,c]/lams[poc][c] for c in range(3))
                    use=bool(groups) and pay+sum(dims[c]/lams[poc][c] for c in range(3))<baseJ
                    ds=dims if use else [limits[poc,c] for c in range(3)]
                    bits=(1 if groups else 0)+(pay if use else 0);j=bits+sum(ds[c]/lams[poc][c] for c in range(3))
                else:use=bits=j=None
                local.append(dict(**base,poc=poc,mode=mode,active=use,signal=bits,J=j,picture_bits=int(rd[poc][0]),weights='/'.join(map(str,ks)),
                      **{f'free_{k}':bounds[c] for c,k in enumerate('YUV')},**{f'anchor_{k}':truth[poc,c] for c,k in enumerate('YUV')}))
        rows.extend(local)
        for phase in ('all','after_first'):
            for mode in ('range','phase','consensus','confirmed','classes'):
                a=[v for v in local if v['poc']>=int(phase=='after_first') and v['mode']==mode];pb=sum(v['picture_bits'] for v in a)
                points.append(dict(**base,period=phase,mode=mode,has_lambda=bool(lams),anchor_bits=pb,
                   J_pct=100*sum(v['J'] for v in a)/pb if lams else None,active=sum(v['active'] for v in a) if lams else None,
                   signal=sum(v['signal'] for v in a) if lams else None,**{f'free_sse_pct_{k}':100*sum(v['free_'+k] for v in a)/sum(v['anchor_'+k] for v in a) for k in 'YUV'}))
        wp=work/f'{case.name}.txt';publish(wp,'\n'.join(samples)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckLatticeConsensus.lean',str(wp)],cwd=ROOT/'lean',text=True).strip()
        identities.append(dict(**base,lean=lean,probe=sha(work/'DecoderApp'),anchor=sha(ref/'stream.bin'),trace=sha(trace),
                               lambda_receipt=sha(enc/'ok.json') if lams else None))
    write_csv(args.out/'curves.csv',curves);write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points)
    publish(args.out/'identity.json',json.dumps(identities,indent=2)+'\n')


if __name__=='__main__':main()
