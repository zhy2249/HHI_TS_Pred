#!/usr/bin/env python3
"""Measure full-precision post-filter SSE on one frozen Current reconstruction."""
import argparse,csv,json,math,os,re,shlex,struct,subprocess,tempfile
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import ROOT,sha


def build_probes(build,work):
    build=build.resolve();work=work.resolve();work.mkdir(parents=True,exist_ok=True)
    for kind,files in [('Encoder',('EncGOP',)),('Decoder',('DecCu','DecLib'))]:
        lib=ROOT/f'source/Lib/{kind}Lib'
        flags=(build/f'source/Lib/{kind}Lib/CMakeFiles/{kind}Lib.dir/flags.make').read_text().splitlines()
        cmd=['c++']
        for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
            cmd.extend(shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' ='))))
        objects=[]
        for name in files:
            source=(lib/(name+'.cpp')).read_text()
            include=f'\n#include "{ROOT}/scripts/ts_r31_centroid.h"\n'
            if name=='EncGOP':
                at=source.index('void EncGOP::xCalculateAddPSNR(Picture *pic,');source=source[:at]+include+source[at:]
                at=source.index('#if ENABLE_QPA',source.index('const CPelUnitBuf &org =',at))
                source=source[:at]+'''  TsR31::inspect(*pic,*m_pcEncLib->getTrQuant(),[&](unsigned c,int x,int y){return int(org.get(CompID(c)).at(x,y));},
       false,pic->m_cs->slice->getLambdas());
'''+source[at:]
            elif name=='DecCu':
                at=source.index('void DecCu::decompressCtu(');source=source[:at]+include+source[at:]
                key='        THROW("Invalid prediction mode");';pos=source.index(key,at);end=source.index('\n      }',pos)+len('\n      }')
                source=source[:end]+'\n      TsR31::captureCU(currCU,*m_pcTrQuant);'+source[end:]
            else:
                at=source.index('void DecLib::finishPicture(int &poc');source=source[:at]+include+source[at:]
                pos=source.index('  TsAudit::picture(*m_pic);',at)
                source=source[:pos]+'''  const auto *r31Org=TsR13DecodeObservation::originalFrame(*m_pic);
  CHECK(!r31Org,"Missing R31 diagnostic original");
  TsR31::inspect(*m_pic,m_cTrQuant,[&](unsigned c,int x,int y){
    return r31Org->plane[c][y*m_pic->getRecoBuf().get(CompID(c)).width+x];},true,nullptr);
'''+source[pos:]
            path=work/(name+'.cpp');path.write_text(source);obj=work/(name+'.o')
            subprocess.run([*cmd,'-I',str(lib),'-c',str(path),'-o',str(obj)],cwd=build,check=True);objects.append(str(obj))
        app=build/f'source/App/{kind}App';lk=shlex.split((app/f'CMakeFiles/{kind}App.dir/link.txt').read_text())
        lk[lk.index('-o')+1]=str(work/(kind+'App'));i=lk.index('-o');lk[i:i]=objects
        subprocess.run(lk,cwd=app,check=True)


def run(case,bin_dir,raw,encode):
    record,ref=read_arm(case.resolve(),'reference');sig=record['signature'];out=raw.resolve()/case.name/('encode' if encode else 'decode')
    out.mkdir(parents=True,exist_ok=True)
    app=(bin_dir/('EncoderApp' if encode else 'DecoderApp')).resolve()
    source=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
    if sha(source)!=sig['identity'][str(source)]:raise ValueError('original source hash')
    identity=dict(reference=sha(ref/'stream.bin'),source=sha(source),probe=sha(app),start=sig['start'])
    ok=out/'ok.json'
    if ok.exists():
        done=json.loads(ok.read_text())
        if done['identity']!=identity or any(sha(out/done['attempt']/n)!=v for n,v in done['outputs'].items()):
            raise ValueError('existing diagnostic has a different execution identity')
        return
    work=Path(tempfile.mkdtemp(prefix='attempt_',dir=out));log=work/'run.log';trace=work/'measure.log'
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    if encode:
        env.update(TS_R24_MODE='0',TS_R20='0')
        cmd=list(record['encode']);cmd[0]=str(app);cmd[cmd.index('-b')+1]=str(work/'stream.bin')
    else:
        env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
                 TS_R13_DECODE_ORIGINAL=str(source),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']))
        cmd=[str(app),'-b',str(ref/'stream.bin')]
    with log.open('x') as f,trace.open('x') as e:subprocess.run(cmd,cwd=record['cwd'],env=env,stdout=f,stderr=e,check=True,timeout=7200)
    pics,ref_rd=check_log(ref/'encode.log',32,False,False)
    got,rd=check_log(log,32,not encode,True)
    if got!=pics or (encode and (rd!=ref_rd or sha(work/'stream.bin')!=identity['reference'])):raise ValueError('diagnostic changed Current')
    rows=[];frames=[];lam=[];witness=[]
    for line in trace.read_text().splitlines():
        f=line.split()
        if f[0]=='R31_F':
            poc,c,w,h,lo,hi,sse,tag,img,src,mismatch=map(int,f[1:])
            native=struct.unpack('>d',int(ref_rd[poc][1+c],16).to_bytes(8,'big'))[0]
            psnr=999.99 if not sse else 10*math.log10(1020**2*w*h/sse)
            if abs(native-psnr)>1e-8:raise ValueError(f'original/PSNR mismatch {case.name} {poc} {c}: {psnr} vs {native}')
            frames.append(dict(poc=poc,component=c,width=w,height=h,lower=lo,upper=hi,sse=sse,tag_hash=tag,rec_hash=img,original_hash=src,late_mismatch=mismatch))
        if f[0]=='R31_C':
            poc,cls,n,neg,ssd,err,m,p,cm,cp=map(int,f[1:])
            rows.append(dict(poc=poc,cls=cls,samples=n,negative=neg,sse=ssd,signed_error=err,minus=m,plus=p,clipped_minus=cm,clipped_plus=cp))
        if f[0]=='R31_L':lam.append(dict(poc=int(f[1]),Y=f[2],U=f[3],V=f[4]))
        if f[0]=='R31_V':witness.append(' '.join(f[1:]))
    if len(frames)!=96 or len(rows)!=384 or (encode and len(lam)!=32):raise ValueError('incomplete picture populations')
    write_csv(work/'classes.csv',rows);write_csv(work/'frames.csv',frames)
    if lam:write_csv(work/'lambda.csv',lam)
    (work/'sample.txt').write_text('\n'.join(witness)+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckCentroid.lean',str(work/'sample.txt')],cwd=ROOT/'lean',text=True).strip()
    files=['frames.csv','classes.csv','sample.txt','measure.log','run.log']+(['lambda.csv','stream.bin'] if encode else [])
    receipt=dict(identity=identity,cmd=cmd,cwd=record['cwd'],env={k:v for k,v in env.items() if k.startswith('TS_')},lean=lean,
                 attempt=work.name,outputs={n:sha(work/n) for n in files},early_late_mismatch=sum(r['late_mismatch'] for r in frames))
    publish(ok,json.dumps(receipt,indent=2)+'\n');print(f'validated {ok} early/late mismatch={receipt["early_late_mismatch"]}',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build',type=Path,default=ROOT/'build/r24')
    p.add_argument('--bin',type=Path,required=True);p.add_argument('--raw',type=Path,default=ROOT/'runs/ts_r31/windows')
    p.add_argument('--compile',action='store_true');p.add_argument('--encode',action='store_true');p.add_argument('cases',nargs='*',type=Path)
    args=p.parse_args()
    if args.compile:build_probes(args.build,args.bin)
    for case in args.cases:run(case,args.bin,args.raw,args.encode)


if __name__=='__main__':main()
