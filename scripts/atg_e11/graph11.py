from common11 import *
import numpy as np,shlex
root=R/'graph';app=root/'Observer'
def build():
    root.mkdir(exist_ok=True)
    bd=W/'build/vscode-r';db=json.loads((bd/'compile_commands.json').read_text());objs=[]
    for file in ('BinDecoder.cpp','CABACReader.cpp'):
        d,=[z for z in db if z['file'].endswith('/'+file)and '/DecoderLib.dir/'in z['command']]
        f=P(d['file']);s='#include "E11GraphLog.h"\n'+f.read_text()
        if file=='CABACReader.cpp':
            key='  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };'
            assert s.count(key)==1
            s=s.replace(key,key+'\n  const unsigned tag=to_underlying(partitioner.chType);\n  orbit::log(cuRestrictedLeft[tag],cuRestrictedAbove[tag],partitioner);')
        else:
            s=s.replace('void BinDecoderBase::start()\n{','void BinDecoderBase::start()\n{\n  orbit::step=0;++orbit::poc;').replace('  probModel.update(bin);','  ++orbit::step;\n  probModel.update(bin);')
            assert s.count('orbit::step')==2
        dst=root/file;write(dst,s)
        cmd=shlex.split(d['command']);obj=dst.with_suffix('.o')
        cmd=cmd[:cmd.index('-o')]+['-I'+str(f.parent),'-I'+str(T),'-c',str(dst),'-o',str(obj)]
        subprocess.run(cmd,check=True,cwd=bd);objs.append(str(obj))
    cwd=bd/'source/App/DecoderApp'
    cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(app);cmd[cmd.index('-o'):cmd.index('-o')]=objs
    subprocess.run(cmd,check=True,cwd=cwd)
    write(root/'observe.sha',sha(app)+' '+sha(T/'E11Graph.h'));sync()
def collect(arg):
    sc,k,n,p=arg[:4]
    dest=root/'trace'/k;dest.mkdir(exist_ok=True,parents=True)
    old=arg[4] if len(arg)>4 else R4/'quad/trace'/k;bit=p/'input.bin';raw=dest/'records.bin'
    h=(root/'observe.sha').read_text()
    assert h==sha(app)+' '+sha(T/'E11Graph.h')
    data=dest/'result.json'
    if data.exists():
        try:
            proof=json.loads(data.read_text())
            if proof['pair']==h and proof['src']==sha(bit) and len(proof['hashes'])==n and all(sha(dest/f'{i}.states')==t for i,t in enumerate(proof['hashes'])):return proof
        except (OSError,ValueError,KeyError):pass
    with (dest/'decode.log').open('wb')as f:subprocess.run([app,'-b',bit],cwd=dest,stdout=f,stderr=f,env=dict(clean(),E11_GRAPH=str(raw)),check=True)
    assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(dest/'decode.log').read_text())==json.loads((p/'ready.json').read_text())['md5']
    a=np.fromfile(raw,'u1').reshape(-1,88);meta=a[:,:8].view('<u4')
    assert np.min(meta[:,0])==1 and np.max(meta[:,0])==n
    count=0
    for i in range(n):
        f=old/f'{i}.events';b=np.fromfile(old/f'{i}.nodes','<u2').reshape(-1,56)
        link=dest/f.name
        if not link.exists():link.symlink_to(f)
        pos=b[:,:2].view('<u4')[:,0]
        reg=np.flatnonzero(np.fromfile(f,'<u2').reshape(-1,29)[:,0]!=65534)
        tick=np.searchsorted(reg,pos)
        mask=meta[:,0]==i+1
        indices=meta[mask,1];assert np.all(indices[:-1]<=indices[1:])
        j=np.searchsorted(indices,tick,'right')-1
        values=a[mask,8:][np.maximum(0,j)]
        # Headers preceding any coded node have a zero-valued neighbourhood.
        valid=(j>=0)&(indices[np.maximum(0,j)]==tick)
        values[~valid]=0
        count+=len(b)
        values.tofile(dest/f'{i}.states')
    proof=dict(hashes=[sha(dest/f'{i}.states')for i in range(n)],case=k,src=sha(bit),pair=h,frames=n,points=len(a),count=count)
    write(data,json.dumps(proof));sync();print(sc,k,n,count,flush=True);return proof
def stage():
    if not app.exists()or not(root/'observe.sha').exists():build()
    for scopes in (FITTING,DEV,PRIMARY+CHECK):
        jobs=list(sources(scopes));collect(jobs[0])
        with futures.ThreadPoolExecutor(2)as pool:list(pool.map(collect,jobs))
        write(root/(scopes[0]+'.seal'),json.dumps({k:sha(root/'trace'/k/'result.json') for sc,k,n,p in jobs}));sync()
if __name__=='__main__':stage()

