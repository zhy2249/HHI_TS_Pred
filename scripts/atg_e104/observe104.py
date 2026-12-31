from common104 import *
import numpy as np,tempfile
app=R10/'observe/Observer'
def collect(task):
    sc,k,n,p=task
    dest=R/'trace'/k;dest.mkdir(exist_ok=True,parents=True)
    log=dest/'decode.log';ready=dest/'receipt.json'
    src=R10/'trace'/k/'receipt.json'
    base=json.loads(src.read_text())
    assert base['observer']==sha(app) and base['input']==sha(p/'input.bin') and base['frames']==n
    if ready.exists():
        d=json.loads(ready.read_text())
        if d['source']==sha(src)and all((dest/f).is_file()and sha(dest/f)==x for f,x in d['files'].items()):return d
    with tempfile.TemporaryDirectory(dir=dest)as tmp:
        with log.open('wb')as out:subprocess.run([app,'-b',p/'input.bin'],stdout=out,stderr=out,check=True,cwd=dest,env=dict(clean(),E10_CAPTURE=str(tmp)))
        m=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',log.read_text(errors='replace'))
        assert m==json.loads((p/'ready.json').read_text())['md5'] and len(m)==n
        files={}
        for i in range(n):
            for ext in ('events','nodes'):
                f=P(tmp)/f'{i}.{ext}';g=dest/f.name
                assert sha(f)==base['files'][f.name]
                if ext=='events':f.replace(g)
                else:
                    # Binary input available to all fit and replay code stops before the temporal array.
                    a=np.fromfile(f,'u1').reshape(-1,400)
                    a[:,:112].copy().tofile(g)
                files[f.name]=sha(g)
        res=dict(case=k,source=sha(src),frames=n,files=files)
        assert files==json.loads((R3/'trace'/k/'receipt.json').read_text())['files']
        write(ready,json.dumps(res));print(sc,k,n,flush=True);return res
def gather(tags):
    with futures.ThreadPoolExecutor(3)as pool:res=list(pool.map(collect,sources(tags)))
    sync();print('verified',len(res),sum(x['frames'] for x in res),flush=True)
if __name__=='__main__':
    if len(sys.argv)==1:
        audit();gather(FITTING)
        for job in ['features','trainsup']:
            loc='fit/'if job=='features'else'trail/'
            known={k:h for k,h in json.loads((R3/'cache-receipt.json').read_text())['rebuild'].items()if k.startswith(loc)}
            if not all((R/k).exists()and sha(R/k)==h for k,h in known.items()):
                compile_cpp(job)
                subprocess.run([R/job,R,','.join(FITTING)],check=True)
            assert len(known)==20 and all(sha(R/k)==h for k,h in known.items())
        sync();print('fit arrays verified',flush=True)
        gather(DEV+PRIMARY+CHECK)
    else:gather(sys.argv[1:])




