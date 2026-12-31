"""Compare release binaries and the independent implementation on a fixed, non-training stream."""
import json
import os
import resource
from pathlib import Path
import subprocess
import tempfile
from evaluate import RUN,ROOT,DEFAULT,check,sha,capture

def collect(on,off,run=RUN):
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','GEOM_','HHI_ATG_'))}
    checks=[]
    def invoke(program,opts,expect,flag=None):
        current=env.copy()
        if flag is not None:current['HHI_ATG_E4']=flag
        p=subprocess.run([program,*opts],env=current,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        out=p.stdout.decode('utf-8',errors='replace')
        check(expect in out,(expect,out[:200],out[-200:]))
        checks.append(dict(program=program.parent.parent.name+'/'+program.name,setting=flag,expected=expect,result=p.returncode))
        return p.returncode,out
    for folder,compiled,depth in [(on,1,4),(off,0,0)]:
        invoke(folder/'EncoderApp',['--help'],f'compiled={compiled} depth={depth}')
        invoke(folder/'EncoderApp',['--help'],f'compiled={compiled} depth=0','0')
        for bad in ('5','-1','04','', '4x'):
            check(invoke(folder/'EncoderApp',['--help'],'Invalid HHI_ATG_E4',bad)[0]==2,bad)
    for d in range(1,5):
        check(invoke(off/'EncoderApp',['--help'],'Invalid HHI_ATG_E4',str(d))[0]==2,'compiled-off')
        invoke(on/'EncoderApp',['--help'],f'compiled=1 depth={d}',str(d))
    key='BQMall_s256_q32'
    root=run/'verified/archive'
    original=DEFAULT/key/'Current.bin'
    for dep in range(5):
        stream=root/f'd{dep}'/key/'test.bin' if dep else original
        rc,body=invoke(on/'DecoderApp',['-b',stream],f'SPS depth={dep}','0')
        check(rc==0 and body.count('(OK)')==32,'depth decoding')
        if dep==0:
            rc,body=invoke(off/'DecoderApp',['-b',stream],'compiled=0')
            check(rc==0 and body.count('(OK)')==32,'legacy decoding')
        if dep==4:
            check(invoke(off/'DecoderApp',['-b',stream],'requires E4 support')[0]!=0,'unsupported markup')
            target=run/'independent'/key
            capture(run/'independent/DecoderTrace',stream,target,32)
            check(all(sha(target/f'{i}.{suffix}')==sha(stream.parent/'captured'/f'{i}.{suffix}')
                      for suffix in ('rbsp','ev') for i in range(32)),'new trace')
    data=dict(checks=checks,binaries={f'{x.parent.name}/{p}':sha(x/p) for x in [on,off] for p in ['EncoderApp','DecoderApp']},
              table=sha(ROOT/'source/Lib/CommonLib/AtgE4Table.inc'),trace=sha(run/'independent/DecoderTrace'))
    (run/'integrated.json').write_text(json.dumps(data,indent=2)+'\n')
    print(len(checks),'checks OK, independent capture matches')
if __name__=='__main__':
    collect(ROOT/'build/atg_e4-on/bin',ROOT/'build/atg_e4-off/bin')
