from measure7 import *
P0=f/'bands';P0.mkdir(exist_ok=True)
def buildsub():
 d=(A/'CommonLib/TrQuant.cpp').read_text()
 i=d.index('void TrQuant::invTransformNxN');j=d.index('  DTRACE_COEFF_BUF',i)
 d=d[:i]+(f/'pass7.h').read_text()+'\n'+d[i:j]+(f/'sub7.inc').read_text()+d[j:]
 p=P0/'TrQuant.cpp';synced(p,d)
 codec.compile_src(e_base,p,'CommonLib',P0/'t.o',['-I'+str(A/'CommonLib')]);codec.link(e_base,'DecoderApp',[P0/'t.o'],P0/'Read')
def getsub(k):
 d=cd(k);pr=P0/'Read'
 if not (d/'band.json').exists():
    if k in test:
        x=case(k);s=x['stream'];md=x['hashes'];r=load(wdir(k,0)/'meta.json')['rec']
    else:
        a,md,s,_=rawinfo(k,True);r=a['reference']
    with tempfile.TemporaryDirectory(dir=d)as p:
        p=P(p);u=p/'o.yuv'
        codec.decoded(pr,s,p,md,'read',u);assert r==sha(u)
        (p/'band.bin').replace(d/'band.bin')
    save(d/'band.json',dict(hash=sha(d/'band.bin'),program=sha(pr),rec=r))
 q=load(d/'band.json');assert sha(pr)==q['program']and q['hash']==sha(d/'band.bin')
 p=np.fromfile(d/'band.bin','<i2');n=0;s=[]
 tabs={}
 while n<len(p):
    a=tuple(map(int,p[n:n+10].view('<i4')));n+=10;j=n+a[3]*a[4]
    assert a not in tabs or np.array_equal(tabs[a],p[n:j])
    tabs[a]=p[n:j];n=j
 for h,u in block7(k):s.append(tabs.pop(h[:5]))
 assert not tabs
 assert n==len(p),(k,n,len(p))
 np.concatenate(s).tofile(d/'unit.i16')
 print(k,len(s),n,flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:buildsub()
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(getsub,learn+dev7+test))
