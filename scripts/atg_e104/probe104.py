from common104 import *
import numpy as np,shlex
root=R/'quad';app=root/'Observer'
def build():
    root.mkdir(exist_ok=True)
    bd=W/'build/vscode-r';db=json.loads((bd/'compile_commands.json').read_text());objs=[]
    for file in ('BinDecoder.cpp','CABACReader.cpp'):
        d,=[z for z in db if z['file'].endswith('/'+file)and '/DecoderLib.dir/'in z['command']]
        f=P(d['file']);s='#include "probe104.h"\n'+f.read_text()
        if file=='CABACReader.cpp':
            s=s.replace('  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };','''  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };
  const unsigned tp=to_underlying(partitioner.chType);
  e104::traceTaps(cs,partitioner,cuRestrictedLeft[tp],cuRestrictedAbove[tp]);''')
            assert s.count('traceTaps')==1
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
    write(root/'observe.sha',sha(app)+' '+sha(T/'taps.inc'));sync()
def collect(arg):
    sc,k,n,p=arg
    dest=root/'trace'/k;dest.mkdir(exist_ok=True,parents=True)
    old=R/'trace'/k;bit=p/'input.bin';raw=dest/'records.bin'
    h=(root/'observe.sha').read_text()
    assert h==sha(app)+' '+sha(T/'taps.inc')
    data=dest/'result.json'
    if data.exists():
        try:
            proof=json.loads(data.read_text())
            if proof['pair']==h and proof['src']==sha(bit) and len(proof['hashes'])==n and all(sha(dest/f'{i}.nodes')==t for i,t in enumerate(proof['hashes'])):return proof
        except (OSError,ValueError,KeyError):pass
    with (dest/'decode.log').open('wb')as f:subprocess.run([app,'-b',bit],cwd=dest,stdout=f,stderr=f,env=dict(clean(),E104_TAPS=str(raw)),check=True)
    assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(dest/'decode.log').read_text())==json.loads((p/'ready.json').read_text())['md5']
    a=np.fromfile(raw,'u1').reshape(-1,36);meta=a[:,:8].view('<u4')
    assert np.min(meta[:,0])==1 and np.max(meta[:,0])==n
    quality=np.zeros((28,3),'int64')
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
        cols=[*range(22,36),*range(40,54)]
        x=b[:,cols]
        for l in [4,5,6,7,14,15,16,17]:
            assert np.all(x[:,l]==values[:,l]),(k,i,l,len(b),len(indices),np.sum(~valid),np.sum(x[:,l]!=values[:,l]))
        quality+=np.stack([(x==values).sum(axis=0),np.abs(x.astype('i')-values).sum(axis=0),np.full(28,len(x))],1)
        b[:,cols]=values
        b.tofile(dest/f'{i}.nodes')
    proof=dict(hashes=[sha(dest/f"{i}.nodes") for i in range(n)],case=k,src=sha(bit),pair=h,frames=n,points=len(a),contacts=int((a[:,8:10]>1).sum()),stats=quality.tolist())
    write(data,json.dumps(proof));sync();print(sc,k,n,len(a),flush=True);return proof
def stage():
    if not app.exists()or not (root/'observe.sha').exists():build()
    if not (root/'files.txt').exists():(root/'files.txt').symlink_to(R/'files.txt')
    for tag in ['teach','trail']:
        if not(root/tag).exists():(root/tag).symlink_to(R/tag,target_is_directory=True)
    for scopes in [FITTING,DEV+PRIMARY+CHECK]:
        jobs=list(sources(scopes));collect(jobs[0])
        with futures.ThreadPoolExecutor(2)as pool:res=list(pool.map(collect,jobs))
        if scopes==FITTING and not(root/'ready.json').exists():
            subprocess.run([R/'features',root,','.join(FITTING)],check=True)
            assert (root/'fit/coverage.csv').read_bytes()==(R/'fit/coverage.csv').read_bytes()
            write(root/'ready.json',json.dumps([sha(root/'fit'/f'{i}.u16')for i in range(20)]))
        sync()
    write(root/'checked.json',json.dumps({k:sha(root/'trace'/k/'result.json')for sc,k,n,p in sources()}));sync()
if __name__=='__main__':stage()

