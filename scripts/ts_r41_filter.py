#!/usr/bin/env python3
"""Inject only at before-DBF, run native filters, then restore and verify the complete Current reference."""
import argparse,csv,json,os,subprocess,tempfile
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import sha
from ts_r31_report import arm
from ts_r39_inverse import diagnostic


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',type=Path,nargs='+')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r24')
    args=p.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    diagnostic(args.build.resolve(),w,phase=3,filtered=True)
    rows=[];points=[];ids=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');sig=rec['signature'];base={k:sig[k] for k in ('sequence','start','qp')}
        _,dc=arm(ROOT/'runs/ts_r31/windows'/case.name/'decode')
        ss={(int(v['poc']),int(v['component'])):int(v['sse']) for v in csv.DictReader((dc/'frames.csv').open())}
        ep=ROOT/'runs/ts_r31/windows'/case.name/'encode';lam={}
        if (ep/'ok.json').exists():
            lr,ew=arm(ep)
            if lr['identity']['reference']!=rec['outputs']['stream.bin']:raise ValueError('lambda mismatch')
            lam={int(v['poc']):[float.fromhex(v[k]) for k in 'YUV'] for v in csv.DictReader((ew/'lambda.csv').open())}
        source=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
        if sha(source)!=sig['identity'][str(source)]:raise ValueError('source identity')
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}; env.update(TS_R13_DECODE_DIAG='1',
             TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',TS_R13_DECODE_ORIGINAL=str(source),
             TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']))
        pics,rd=check_log(ref/'encode.log',32,False,False);folder=w/case.name;folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='native_frames_',dir=folder) as tmp:
            yuv=Path(tmp)/'control.yuv';stamp=folder/'stamps.txt';env.update(TS_R41_ANCHOR_YUV=str(yuv),TS_R41_STAMPS=str(stamp))
            for name,phase,k in [('current',0,0),('even_in',0,-1),('odd_out',1,1),('opposed',2,1)]:
                log=folder/f'{name}.log';trace=folder/f'{name}.trace';cmd=[str(w/'DecoderApp'),'-b',str(ref/'stream.bin')]
                if not k:cmd+=['-o',str(yuv),'--OutputBitDepth=10','--OutputBitDepthC=10']
                with log.open('w') as f,trace.open('w') as e:
                    subprocess.run(cmd,env=dict(env,TS_R41_PHASE_MODE=str(phase),TS_R41_FILTER_K=str(k)),stdout=f,stderr=e,check=True,timeout=240)
                if check_log(log,32,True,True)[0]!=pics:raise ValueError('restored output differs from anchor')
                lines=trace.read_text().splitlines()
                if not k:
                    stamps=[l.split(' ',1)[1] for l in lines if l.startswith('R41_STAMP ')]
                    if len(stamps)!=32:raise ValueError('control count')
                    publish(stamp,'\n'.join(stamps)+'\n');continue
                cur=[]
                for l in lines:
                    if not l.startswith('R41_FILTER '):continue
                    poc,c,a,b,n=map(int,l.split()[1:])
                    if ss[poc,c]!=a:raise ValueError('wrong restored SSE')
                    cur.append(dict(**base,role=name,poc=poc,component=c,anchor=a,test=b,changed=n,delta=b-a))
                if len(cur)!=96:raise ValueError('incomplete actual filter effects')
                rows.extend(cur)
                for period in ('all','after_first'):
                    first=int(period=='after_first');a=[v for v in cur if v['poc']>=first]
                    bits=sum(int(v[0]) for i,v in rd.items() if i>=first)
                    points.append(dict(**base,role=name,period=period,anchor_bits=bits,changed=sum(v['changed'] for v in a),
                       filtered_J_pct=100*sum(v['delta']/lam[v['poc']][v['component']] for v in a)/bits if lam else None,
                       **{f'delta_sse_{z}':sum(v['delta'] for v in a if v['component']==c) for c,z in enumerate('YUV')}))
                ids.append(dict(**base,role=name,stream=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),pre_and_final=sha(stamp),trace=sha(trace),restored_md5=32))
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points);publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
