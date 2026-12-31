"""Verify exact HHI emitter output and separately probe native arithmetic-stage time."""
from pathlib import Path
import csv,json,shlex,subprocess,argparse,os
from statistics import median
from evaluate import ROOT,RUN,sha,save,check
from timing import CASES
from jcost import rows

def build(name):
    base=ROOT/('build/atg_e42-on' if name=='tail' else 'build/atg_e4-'+name)
    db=json.loads((base/'compile_commands.json').read_text())
    cmd=shlex.split(next(x['command'] for x in db if x['file'].endswith('/BinEncoder.cpp') and 'CMakeFiles/EncoderLib.dir' in x['command']))
    prog=base/'bin/ObservedPath'
    libs=[str(base/'lib'/f'lib{lib}.a') for lib in ['EncoderLib','DecoderLib','Utilities','CommonLib']]
    subprocess.run(cmd[:cmd.index('-o')]+['-I'+str(ROOT/'source/Lib'),str(Path(__file__).with_suffix('.cpp')),*libs,'-o',prog],check=True)
    return prog

def verify(a):
    exe=[ROOT/'build'/('atg_e4-'+k)/'bin/ObservedPath' for k in ['off','on']]
    if not a.no_build:
        for k in ['off','on']:build(k)
    table=[];cost=[]
    for v in rows(a.index/'points.csv'):
        dest=(a.run/v['test_source']).parent
        meta=json.loads((dest/'result.json').read_text())
        n=meta['frames'];tag=v['case']
        src=(a.run/'windows'/tag) if dest.parent.parent.name=='archive' else dest/'current'
        frames=rows(dest/'detail.csv')
        def call(kind,loops):
            dep=meta['depth'] if kind else 0
            ref=(dest/'captured') if dep else src
            line=subprocess.check_output([exe[kind],src,ref,str(dep),str(n),str(loops)],text=True).split()
            count,reg,bypass,size,d,repeat=map(int,line[:6])
            check((count,d,repeat)==(n,dep,loops) and size*8==sum(int(q['payloadt' if kind else 'payload0']) for q in frames),'sizes')
            check(reg==sum(int(q['regular']) for q in frames) and bypass==sum(int(q['ep']) for q in frames),'counts')
            return reg,bypass,size,float(line[-1])/loops
        if a.benchmark:
            if tag not in CASES or meta['depth']!=4:continue
            for j in range(4):
                vals=[[],[]]
                for d in ([0,1,1,0] if j%2==0 else [1,0,0,1]):
                    reg,bypass,_,time=call(d,8)
                    vals[d].append(time)
                x,y=(sum(c)/2 for c in vals)
                cost.append(dict(case=tag,block=j,events=reg,bypass=bypass,base_ms=x*1000,test_ms=y*1000,
                                 diff_ms=(y-x)*1000,ns_per_regular=(y-x)*1e9/reg))
        else:
            reg,ep,z0,_=call(0,1)
            _,_,zt,_=call(1,1)
            table.append(dict(cohort=v['cohort'],case=tag,depth=meta['depth'],frames=n,
                              regular=reg,bypass=ep,bytes0=z0,bytesT=zt,comparison='identical'))
    if a.benchmark:
        save(a.index/'emission_time.csv',cost)
        print('median ns / regular',median(x['ns_per_regular'] for x in cost))
    else:
        save(a.index/'native_replay.csv',table)
        print('matched paths',len(table),'frames across versions',sum(x['frames'] for x in table))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--index',type=Path,required=True)
    p.add_argument('--benchmark',action='store_true')
    p.add_argument('--no-build',action='store_true')
    verify(p.parse_args())
