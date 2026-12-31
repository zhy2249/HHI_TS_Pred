from common104 import *
import numpy as np,shlex
root=R/'above';app=root/'Observer'
def build():
    root.mkdir(exist_ok=True)
    bd=W/'build/vscode-r';db=json.loads((bd/'compile_commands.json').read_text());objs=[]
    for file in ('BinDecoder.cpp','DecSlice.cpp'):
        d,=[z for z in db if z['file'].endswith('/'+file)and '/DecoderLib.dir/'in z['command']]
        f=P(d['file']);s='#include "above.h"\n'+f.read_text()
        if file=='DecSlice.cpp':
            key='cabacReader.updateCtxs(getBinVector(ctuXPosInCtus));'
            s=s.replace(key,'recordSamples(*getBinVector(ctuXPosInCtus));\n      '+key)
            assert s.count('recordSamples')==1
        else:
            s=s.replace('  path.start();','  path.start();e104::regIndex=0;++e104::ordinal;').replace('  if(path.mode)path.advance','  ++e104::regIndex;\n  if(path.mode)path.advance')
            assert s.count('regIndex')==2
        dst=root/file;write(dst,s)
        cmd=shlex.split(d['command']);obj=dst.with_suffix('.o')
        cmd=cmd[:cmd.index('-o')]+['-I'+str(f.parent),'-I'+str(T),'-c',str(dst),'-o',str(obj)]
        subprocess.run(cmd,check=True,cwd=bd);objs.append(str(obj))
    cwd=bd/'source/App/DecoderApp'
    cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(app);cmd[cmd.index('-o'):cmd.index('-o')]=objs
    subprocess.run(cmd,check=True,cwd=cwd)
    write(root/'observe.sha',sha(app)+' '+sha(T/'above.h'));sync()
def run(arg):
    sc,k,n,p=arg
    dest=root/k;dest.mkdir(exist_ok=True)
    h=sha(app);mark=dest/'check.json';res=dest/'short.bin'
    if mark.exists():
        try:
            if json.loads(mark.read_text())==[h,sha(res),sha(p/'input.bin')]:return
        except (OSError,ValueError):pass
    with (dest/'decode.log').open('wb')as f:subprocess.run([app,'-b',p/'input.bin'],cwd=dest,stdout=f,stderr=f,env=dict(clean(),E104_ABOVE=str(res)),check=True)
    assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(dest/'decode.log').read_text())==json.loads((p/'ready.json').read_text())['md5']
    data=np.fromfile(res,'<u4').reshape(-1,3);assert data[:,0].max()<=n and data[:,0].min()>=1
    v=root.parent/'quad/trace'/k/'short.bin'
    if not v.exists():v.symlink_to(res)
    write(mark,json.dumps([h,sha(res),sha(p/'input.bin')]));sync()
    print(k,len(data),flush=True)
if __name__=='__main__':
    while not (R/'K1/smoke.csv').exists():time.sleep(2)
    if not (root/'observe.sha').exists():build()
    assert (root/'observe.sha').read_text()==sha(app)+' '+sha(T/'above.h')
    tasks=list(sources(DEV+PRIMARY+CHECK))
    run(tasks[0])
    with futures.ThreadPoolExecutor(2)as ex:list(ex.map(run,tasks))
    write(root/'done.json',json.dumps({k:sha(root/k/'check.json')for sc,k,n,p in tasks}));sync()

