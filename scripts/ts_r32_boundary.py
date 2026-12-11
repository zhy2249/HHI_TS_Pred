#!/usr/bin/env python3
"""Read original-depth pixels and frozen decoded TU geometry after the actual final clip."""
import argparse,csv,json,os,shlex,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import sha
from ts_r31_report import arm


def build_probe(build,work,observer='ts_r32_boundary.h',namespace='TsR32'):
    lib=ROOT/'source/Lib/DecoderLib';s=(lib/'DecLib.cpp').read_text()
    key='void DecLib::finishPicture(int &poc';i=s.index(key)
    s=s[:i]+f'#include "{ROOT}/scripts/{observer}"\n'+s[i:]
    at=s.index('  TsAudit::picture(*m_pic);',i)
    s=s[:at]+'''  const auto *r32Org=TsR13DecodeObservation::originalFrame(*m_pic);
  CHECK(!r32Org,"Missing R32 diagnostic original");
  TsR32::inspect(*m_pic,[&](unsigned c,int x,int y){return r32Org->plane[c][y*m_pic->getRecoBuf().get(CompID(c)).width+x];});
'''.replace('TsR32::inspect',namespace+'::inspect')+s[at:]
    if namespace in ('TsR34','TsR35'):
        anchor='  m_deblockingFilter.deblockingFilterPic(cs);'
        assert s.count(anchor)==1
        s=s.replace(anchor,'  TsR34::first.take(*m_pic);\n'+anchor)
        # The capture precedes finishPicture in this source file.
        header=f'#include "{ROOT}/scripts/{observer}"\n'
        s=s.replace(header,'').replace('void DecLib::executeLoopFilters()',header+'void DecLib::executeLoopFilters()',1)
    src=work/'DecLib.cpp';src.write_text(s);obj=work/'DecLib.o'
    flags=(build/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines();cmd=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd.extend(shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' ='))))
    subprocess.run([*cmd,'-I',str(lib),'-c',str(src),'-o',str(obj)],cwd=build,check=True)
    app=build/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(work/'DecoderApp');link.insert(link.index('-o'),str(obj));subprocess.run(link,cwd=app,check=True)


def measure(case,w):
    rec,ref=read_arm(case.resolve(),'reference');sig=rec['signature'];base={k:sig[k] for k in ('sequence','qp','start')}
    source=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
    if sha(source)!=sig['identity'][str(source)]:raise ValueError('input signature')
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
               TS_R13_DECODE_ORIGINAL=str(source),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']))
    log=w/f'{case.name}.log';trace=w/f'{case.name}.trace'
    with log.open('w') as f,trace.open('w') as g:
        subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],env=env,stdout=f,stderr=g,check=True)
    pics,rd=check_log(ref/'encode.log',32,False,False)
    if pics!=check_log(log,32,True,True)[0]:raise ValueError('decoder mismatch')
    _,r31=arm(ROOT/'runs/ts_r31/windows'/case.name/'decode')
    original={(int(r['poc']),int(r['component'])):int(r['sse']) for r in csv.DictReader((r31/'frames.csv').open())}
    edges=[];samples=[];rows=[];frames=[]
    for l in trace.read_text().splitlines():
        f=l.split()
        if f[0]=='R32_F':
            poc,c,width,height,count,a,b,g,sse=map(int,f[1:])
            if original[poc,c]!=sse or 2*b>2*a+g or g>0:raise ValueError('reference SSE or graph mismatch')
            frames.append(dict(**base,poc=poc,component=c,width=width,height=height,edges=count,before=a,after=b,bound=g,sse=sse))
        elif f[0]=='R32_C':
            poc,c,k,*v=map(int,f[1:]);rows.append(dict(**base,poc=poc,component=c,ts=k//2,dc=k%2,**dict(zip(
                ('blocks','active','pixels','moved','base','delta','opposite','oracle','correct','wrong','boundary'),v))))
        elif f[0]=='R32_E':edges.append(' '.join(f[1:]))
        elif f[0]=='R32_V':samples.append(' '.join(f[1:]))
    if len(frames)!=96 or len(rows)!=384:raise ValueError('incomplete coverage')
    checked=[]
    for name,values,ex in [('edges',edges,'CheckBoundaryDC.lean'),('samples',samples,'CheckCentroid.lean')]:
        path=w/f'{case.name}_{name}.txt';publish(path,'\n'.join(values)+'\n')
        checked.append(subprocess.check_output(['lake','env','lean','--run',ex,str(path)],cwd=ROOT/'lean',text=True).strip())
    return rows,frames,dict(**base,checks=checked,anchor=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),trace=sha(trace))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',nargs='+',type=Path);p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--build',type=Path,default=ROOT/'build/r24');args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w);rows=[];frames=[];ids=[];points=[]
    for case in args.cases:
        r,f,e=measure(case,w);rows.extend(r);frames.extend(f);ids.append(e)
        for phase in ('all','after_first'):
            first=int(phase=='after_first')
            for c in range(3):
                cells=[x for x in r if x['poc']>=first and x['component']==c]
                total=sum(x['sse'] for x in f if x['poc']>=first and x['component']==c)
                sums={k:sum(x[k] for x in cells) for k in ('pixels','blocks','active','moved','delta','opposite','oracle','correct','wrong','boundary')}
                # Picture flags split TS and regular components; each has one coherent local decision.
                opt=sum(min(0,sum(x['delta'] for x in cells if x['poc']==poc and x['ts']==ts)) for poc in range(first,32) for ts in (0,1))
                points.append(dict(case=case.name,period=phase,component=c,**sums,anchor_sse=total,
                                   always_sse_pct=100*sums['delta']/total,optional_sse_pct=100*opt/total,
                                   oracle_sse_pct=100*sums['oracle']/total))
    write_csv(args.out/'classes.csv',rows);write_csv(args.out/'frames.csv',frames);write_csv(args.out/'points.csv',points)
    publish(args.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
