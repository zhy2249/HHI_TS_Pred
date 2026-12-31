from hub import *
import runpy
W0=P('/home/zhy/.codex/worktrees/atg-e10/HHI_TS_pred')
def recoverable():
    assert W.resolve()==W0 and R.resolve()==W0/'runs/atg_e10_20261217'
    scope=list(sources(TAGS+['classB','freshB']))
    assert len(scope)==81
    obs=R/'observe/Observer';finger=sha(obs)
    assert obs.is_file()and os.access(obs,os.X_OK)and os.access(R/'features',os.X_OK)
    files=[]
    for sc,k,n,folder in scope:
        base=R/'trace'/k
        assert base.resolve()==base and base.parent==R/'trace'
        v=json.loads((base/'receipt.json').read_text())
        assert v['case']==k and v['observer']==finger and sha(folder/'input.bin')==v['input']and len(v['files'])==2*n
        for i in range(n):
            for ext in ['events','nodes']:
                f=base/f'{i}.{ext}'
                assert f.is_file()and not f.is_symlink()and f.stat().st_size>0 and sha(f)==v['files'][f.name]
                files.append(f)
    assert len(files)==2976
    for x in rows(R/'fit/coverage.csv'):
        g=int(x['g']);p=R/'fit'/f'{g}.u16'
        assert 0<=g<20 and p.is_file() and p.resolve()==p and p.stat().st_size==int(x['sample'])*642
        files.append(p)
    assert len(set(files))==2996
    return files
def purge():
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],cwd=R/'delivery',check=True)
    files=recoverable()
    n=sum(p.stat().st_size for p in files)
    h={str(p.relative_to(R)):sha(p) for p in files if p.suffix=='.u16'}
    write(R/'temporary.json',json.dumps(dict(recomputable=n,files=len(files),fit=h),indent=1))
    sync()
    for f in files:f.unlink()
    sync();print(n,'bytes',round(n/2**30,3),'GiB')
def rebuild():
    collect=runpy.run_path(str(T/'capture.py'))['collect']
    with futures.ThreadPoolExecutor(3)as work:list(work.map(collect,list(sources(TAGS+['classB','freshB']))))
    subprocess.run([R/'features',R,','.join(FITTING)],check=True)
    for path,q in json.loads((R/'temporary.json').read_text())['fit'].items():assert sha(R/path)==q
    recoverable()
if __name__=='__main__':
    if sys.argv[1]=='rebuild':rebuild()
    if sys.argv[1]=='remove-owned-cache':purge()
