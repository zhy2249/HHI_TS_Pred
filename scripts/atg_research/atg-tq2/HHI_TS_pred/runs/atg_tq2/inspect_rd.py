from common import *
import concurrent.futures
def run1(case,ver='U32'):
    v=jsonfile(R/'u32.json')
    app=R/'TQ2Read';assert sha(app)==v['hashes']['TQ2Read']
    n=int(cat[case]['frames']);root,d=area(case)
    if ver=='Current':p=root/'input.bin'
    elif ver=='Raw':
        app=W/'bin/release/DecoderApp';p=root/'input.bin'
    elif ver=='U32':p=R/'shared'/case/'127/stream.bin'
    elif ver=='E32':p=R/'locked'/case/'127/stream.bin'
    else:raise ValueError(ver)
    dest=R/'native'/case;dest.mkdir(exist_ok=True,parents=True)
    out=subprocess.run([app,'-b',p],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(PATH=os.environ['PATH'],HOME=str(home)))
    a=out.stdout.decode(errors='replace');(dest/(ver+'.log')).write_text(a)
    h=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',a)
    status=(out.returncode==0 and h==d['md5'] and len(h)==n and ((ver not in ('U32','E32'))or ('TQ2-E32 SPS D27F' if ver=='E32' else 'TQ2-U32 SPS D381') in a))
    print(ver,case,status,len(h),flush=True)
    return dict(name=ver,case=case,expected=n,md5=len(h),match=status,exit=out.returncode,sha=sha(p),app=sha(app))
def check():
    points=jsonfile(R/'u32.json')['native']
    a=[]
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        a=list(pool.map(run1,points))
    for k in [points[0],points[7]]:a.extend([run1(k,'Current'),run1(k,'E32')])
    save(R/'native.csv',a)
    assert all(x['match']for x in a)
if __name__=='__main__':check()
