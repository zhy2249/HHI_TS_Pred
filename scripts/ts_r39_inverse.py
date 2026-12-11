#!/usr/bin/env python3
"""Replay signed first-level inverse-quantization responses with the actual inverse transform."""
import argparse,csv,json,os,shlex,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import sha
from ts_r31_report import arm


def diagnostic(build,w,phase=None,filtered=False):
    objects=[]
    files=[('Common','TrQuant'),('Decoder','DecCu'),('Decoder','DecLib')]
    if phase is not None:files.append(('Common','DepQuant'))
    for libname,name in files:
        lib=ROOT/f'source/Lib/{libname}Lib';src=(lib/f'{name}.cpp').read_text()
        inc=f'#include "{ROOT}/scripts/ts_r39_inverse.h"\n'
        if phase is not None:inc=f'#define TS_R41_PHASE {phase}\n#include "{ROOT}/scripts/ts_r41_states.h"\n'+inc
        if filtered:inc=f'#define TS_R41_REPLAY_FILTER 1\n#include "{ROOT}/scripts/ts_r41_filter.h"\n'+inc
        if name=='TrQuant':
            a=src.index('void TrQuant::invTransformNxN(');b=src.index('\n}',a)
            src=src[:a]+inc+src[a:b]+'''
  TsR39::trial(tu,compID,tempCoeff,pResi,[&](const CCoeffBuf &input,PelBuf &output){
    if(tu.mtsIdx[compID]==MtsType::SKIP)xITransformSkip(input,output,tu,compID);
    else xIT(tu,compID,input,output);
  });'''+src[b:]
        elif name=='DepQuant':
            a=src.index('void Quantizer::dequantBlock(');end=src.index('\n}',a)
            # This function lives inside DQIntern: put the shared observer include at global scope.
            entry=src.index('namespace DQIntern')
            head=src[:entry]+f'#include "{ROOT}/scripts/ts_r41_states.h"\n'+src[entry:a]
            body=src[a:end]
            needle='  const TCoeff      *qCoeff   = tu.getCoeffs(compID).buf;'
            assert body.count(needle)==1;body=body.replace(needle,needle+'\n  TsR41::state.start(tu,compID,numCoeff,stateTransTab);')
            needle='      int64_t                nomTCoeff ='
            assert body.count(needle)==1;body=body.replace(needle,'      TsR41::state.note(tu,compID,rasterPos,state,int(qAbs));\n'+needle)
            src=head+body+src[end:]
        elif name=='DecCu':
            start='void DecCu::xIntraRecBlk(TransformUnit &tu, const CompID compID)\n{';assert src.count(start)==1
            src=src.replace(start,inc+start+'\n  TsR39::begin(tu,compID);')
            start='void DecCu::xDecodeInterTU(TransformUnit &currTU, const CompID compID)\n{';assert src.count(start)==1
            src=src.replace(start,start+'\n  TsR39::begin(currTU,compID);')
            key='  ClpRng clpRng = tu.cu->cs->slice->setNewClipRange(true, &m_pcReshape->m_fwdLUT, compID);';assert src.count(key)==1
            src=src.replace(key,key+'\n  TsR39::consume(tu,compID,piPred,piResi,clpRng,m_pcReshape->m_invLUT);')
            key='      picRecoBuff.rspSignal(m_pcReshape->m_fwdLUT);'
            a=src.index('void DecCu::xDecodeInterTU(');b=src.index('void DecCu::xDecodeInterTexture(',a);body=src[a:b]
            assert body.count(key)==1;body=body.replace(key,key+'\n      TsR39::consume(currTU,currCompID,picRecoBuff,compResiBuf,clpRng,m_pcReshape->m_invLUT);')
            key='      currTU.cs->getRecoBuf(currTU.blocks[currCompID])\n        .reconstruct(cs.getPredBuf(currTU.blocks[currCompID]), compResiBuf, clpRng);'
            assert body.count(key)==1;body=body.replace(key,'      TsR39::consume(currTU,currCompID,cs.getPredBuf(currTU.blocks[currCompID]),compResiBuf,clpRng,m_pcReshape->m_invLUT);\n'+key)
            src=src[:a]+body+src[b:]
        else:
            key='void DecLib::executeLoopFilters()';assert src.count(key)==1;src=src.replace(key,inc+key)
            key='  m_deblockingFilter.deblockingFilterPic(cs);';assert src.count(key)==1;src=src.replace(key,'  TsR39::verifyPre(*m_pic);\n'+key)
            a=src.index('void DecLib::finishPicture(int &poc');i=src.index('  TsAudit::picture(*m_pic);',a);src=src[:i]+'  TsR39::finish(*m_pic);\n'+src[i:]
        file=w/f'{name}.cpp';file.write_text(src);obj=w/f'{name}.o'
        flags=(build/f'source/Lib/{libname}Lib/CMakeFiles/{libname}Lib.dir/flags.make').read_text().splitlines();cmd=['c++']
        for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd.extend(shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' ='))))
        subprocess.run([*cmd,'-I',str(lib),'-c',str(file),'-o',str(obj)],cwd=build,check=True);objects.append(str(obj))
    app=build/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(w/'DecoderApp');i=link.index('-o');link[i:i]=objects;subprocess.run(link,cwd=app,check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',type=Path,nargs='+')
    p.add_argument('--phase',type=int,choices=(0,1,2),help='R41 even only, odd only, or opposed')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r24')
    args=p.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    diagnostic(args.build.resolve(),w,args.phase);rows=[];points=[];meta=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');sig=rec['signature'];base={k:sig[k] for k in ('sequence','qp','start')}
        source=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
        if sha(source)!=sig['identity'][str(source)]:raise ValueError('source signature')
        _,d=arm(ROOT/'runs/ts_r31/windows'/case.name/'decode')
        tr={int(x['poc']):int(x['sse']) for x in csv.DictReader((d/'frames.csv').open()) if x['component']=='0'}
        enc=ROOT/'runs/ts_r31/windows'/case.name/'encode';lam={}
        if (enc/'ok.json').exists():
            er,ew=arm(enc)
            if er['identity']['reference']!=rec['outputs']['stream.bin']:raise ValueError('lambda source mismatch')
            lam={int(x['poc']):float.fromhex(x['Y']) for x in csv.DictReader((ew/'lambda.csv').open())}
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')};env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',
            TS_R13_DECODE_MAX_POC='2147483647',TS_R13_DECODE_ORIGINAL=str(source),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']))
        log,trace=[w/f'{case.name}.{k}' for k in ('log','trace')]
        with log.open('w') as f,trace.open('w') as e:subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],env=env,stdout=f,stderr=e,check=True)
        pics,rd=check_log(ref/'encode.log',32,False,False)
        if pics!=check_log(log,32,True,True)[0]:raise ValueError('native shadow was not neutral')
        samples=[];cur=[];verify={};fields={}
        for line in trace.read_text().splitlines():
            f=line.split()
            if f[0]=='R39_B':
                poc,n,m=map(int,f[1:])
                if m:raise ValueError('real sample path mismatch')
                verify[poc]=n
            elif f[0]=='R39_F':
                poc,n=map(int,f[1:]);fields[poc]=n
            elif f[0]=='R39_C':
                poc,cls,k,tus,nz,one,pixels,changes,pre,post,dp,df=map(int,f[1:])
                cur.append(dict(**base,poc=poc,ts=cls//2,multiple=cls%2,k=k,tus=tus,nz=nz,one=one,pixels=pixels,
                     changed=changes,pre_sse=pre,final_sse=post,pre_delta=dp,unity_final_delta=df))
            elif f[0] in ('R39_Z','R39_V'):samples.append(line[4:])
        if tr!=fields or len(cur)!=512 or any(sum(x['pixels'] for x in cur if x['poc']==i and x['k']==1)!=verify[i] for i in tr):raise ValueError('picture/owner coverage mismatch')
        rows.extend(cur)
        for phase in ('all','after_first'):
            first=int(phase=='after_first');B=sum(int(v[0]) for i,v in rd.items() if i>=first);Y=sum(v for i,v in tr.items() if i>=first)
            for cls in (-1,0,1,2,3):
                for k in (-2,-1,1,2):
                    a=[v for v in cur if v['poc']>=first and v['k']==k and (cls<0 or cls==2*v['ts']+v['multiple'])]
                    sums={f:sum(v[f] for v in a) for f in ('tus','nz','one','pixels','changed','pre_sse','final_sse','pre_delta','unity_final_delta')}
                    points.append(dict(**base,period=phase,cls=cls,k=k,**sums,whole_final_sse=Y,picture_bits=B,
                       pre_J_pct=100*sum(v['pre_delta']/lam[v['poc']] for v in a)/B if lam else None,
                       unity_J_pct=100*sum(v['unity_final_delta']/lam[v['poc']] for v in a)/B if lam else None,
                       unity_whole_sse_pct=100*sums['unity_final_delta']/Y))
        wp=w/f'{case.name}.txt';publish(wp,'\n'.join(samples)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckQuantCentroid.lean',str(wp)],cwd=ROOT/'lean',text=True).strip()
        meta.append(dict(**base,phase=args.phase,lean=lean,anchor=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),trace=sha(trace),matched_pre_samples=sum(verify.values()),
                         lambda_receipt=sha(enc/'ok.json') if lam else None))
    write_csv(args.out/'pictures.csv',rows);write_csv(args.out/'points.csv',points);publish(args.out/'identity.json',json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':main()
