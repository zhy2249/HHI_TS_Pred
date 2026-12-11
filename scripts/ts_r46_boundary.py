#!/usr/bin/env python3
"""Recompute the native sign combinations for two causal boundary estimates and replay each flag stream in coding order."""
import argparse
import csv
import json
import shlex
import subprocess
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder


def replace(src,old,new):
    if src.count(old)!=1:raise ValueError(f'native sign hook changed: {old}')
    return src.replace(old,new)


def instrument(name,src):
    inc=f'#include "{ROOT}/scripts/ts_r46_probe.h"\n'
    if name=='CABACReader':
        a=src.index('void CABACReader::residual_coding_sign(');e=src.index('\n}\n',a);b=src[a:e]
        for ctx in ('ctxIdxGt1','ctxIdxEq1'):
            b=replace(b,f'm_binDecoder.decodeBin({ctx})',f'TsR46::observed.read(m_binDecoder,tu,compID,{ctx},k,numPredSigns)')
        return src[:a]+inc+b+src[e:]
    a=src.index('namespace SignPred\n');src=src[:a]+inc+src[a:]
    key='  SignPred::predBorder(area, recoBuf, predBuf, compID, predResiBorder, defaultVal, fwdLUT);'
    src=replace(src,key,key+'\n  TsR46::observed.prepare(tu,compID,area,recoBuf,predBuf,predResiBorder,fwdLUT);')
    for key,i,v in [('  prdCosts[0] = allPosCost << SIGN_PRED_MAX_NUM;','0','allPosCost'),
                    ('    prdCosts[curSigns] = (cost << SIGN_PRED_MAX_NUM) | curSigns;','curSigns','cost')]:
        src=replace(src,key,key+f'\n    TsR46::observed.score({i},{v},first,last,resiBorder,reshapeChroma,chromaScale,maxVal);')
    a=src.index('bool TrQuant::recCoeffSigns(');e=src.index('\n}\n',a)
    body=replace(src[a:e],'  return true;','  TsR46::observed.resolve(tu,resCompID,predSignPositions,signsPredArea,sgnPrdCosts);\n  return true;')
    return src[:a]+body+src[e:]


def build_decoder(build,work,definitions=()):
    objects=[]
    for name,library in [('CABACReader','DecoderLib'),('TrQuant','CommonLib')]:
        src=ROOT/'source/Lib'/library
        source=instrument(name,(src/(name+'.cpp')).read_text())
        path=work/(name+'.cpp');path.write_text(''.join(f'#define {k} 1\n' for k in definitions)+source)
        flags=(build/f'source/Lib/{library}/CMakeFiles/{library}.dir/flags.make').read_text().splitlines()
        cmd=['c++']
        for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
            cmd.extend(shlex.split(next(x.split('=',1)[1] for x in flags if x.startswith(k+' ='))))
        obj=work/(name+'.o');subprocess.run([*cmd,'-I',str(src),'-c',str(path),'-o',str(obj)],cwd=build,check=True);objects.append(str(obj))
    app=build/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(work/'DecoderApp');i=link.index('-o');link[i:i]=objects;subprocess.run(link,cwd=app,check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').exists():build_decoder(a.build.resolve(),w)
    detail=[];points=[];ids=[];coverage=[]
    for name in a.names:
        _,ref=read_arm(folder(name),'reference');dest=w/name;dest.mkdir(exist_ok=True)
        log=dest/'decode.log';trace=dest/'trace.log'
        with log.open('w') as o,trace.open('w') as e:
            subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=o,stderr=e,check=True)
        md5,rd=check_log(ref/'encode.log',32,False,False)
        if check_log(log,32,True,True)[0]!=md5 or list(rd)!=list(range(32)):raise ValueError('original sign reconstruction or POC mismatch')
        cur=[];samples=[]
        for line in trace.read_text().splitlines():
            if line.startswith('R46_V '):samples.append(line[6:])
            if not line.startswith('R46_P '):continue
            poc,c,intra,multiple,m,n,changed,base1,alt1,orig,fixed,adaptive,starts,resets=map(int,line[6:].split())
            if not m and (orig!=adaptive or changed or orig!=fixed or base1!=alt1):raise ValueError('unmodified CABAC replay differs')
            cur.append(dict(name=name,poc=poc,component=c,intra=intra,multiple=multiple,method=('native','constant','local')[m],
                bins=n,changed=changed,native_errors=base1,errors=alt1,orig=orig,fixed=fixed,adaptive=adaptive,starts=starts,
                inside_resets=resets,anchor_bits=int(rd[poc][0])))
        prior=ROOT/'runs/ts_r45/counts'/name
        if json.loads((prior/'identity.json').read_text())['stream']!=sha(ref/'stream.bin'):
            raise ValueError('independent sign trace references a different stream')
        observed=list(csv.DictReader((prior/'pictures.csv').open()))
        for poc in rd:
            expected=[v for v in observed if int(v['poc'])==poc]
            v=[x for x in cur if x['method']=='native' and x['poc']==poc]
            truth=[sum(int(z[k]) for z in expected) for k in ('bins','ones','native_frac')]
            if truth!=[sum(z[k] for z in v) for k in ('bins','native_errors','orig')]:
                raise ValueError(f'independent sign count/price mismatch on POC {poc}')
            coverage.append(dict(name=name,poc=poc,bins=truth[0],errors=truth[1],native_frac=truth[2],picture_bits=int(rd[poc][0])))
        detail.extend(cur)
        for start in (0,1):
            bits=sum(int(t[0]) for i,t in rd.items() if i>=start)
            for method in ('native','constant','local'):
                for channel in (-1,0,1,2):
                    part=[x for x in cur if x['poc']>=start and x['method']==method and (channel<0 or x['component']==channel)]
                    sums={k:sum(x[k] for x in part) for k in ('bins','changed','native_errors','errors','orig','fixed','adaptive','starts','inside_resets')}
                    points.append(dict(name=name,method=method,first_poc=start,component=channel,**sums,picture_bits=bits,
                        fixed_pct=100*(sums['fixed']-sums['orig'])/32768/bits,feedback_pct=100*(sums['adaptive']-sums['orig'])/32768/bits))
        path=dest/'states.txt';publish(path,'\n'.join(samples)+'\n')
        check=subprocess.check_output(['lake','env','lean','--run','CheckBoundarySlope.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(name=name,stream=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),
            sources={f:sha(w/f) for f in ('TrQuant.cpp','CABACReader.cpp')},trace=sha(trace),lean=check,md5=len(md5)))
    write_csv(out/'coverage.csv',coverage);write_csv(out/'pictures.csv',detail);write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
