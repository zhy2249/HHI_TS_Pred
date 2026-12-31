from bank7 import *
from measure7 import A
Z7=f/'slopes';Z7.mkdir(exist_ok=True)
def build():
 d=(A/'CommonLib/TrQuant.cpp').read_text()
 i=d.index('void TrQuant::invTransformNxN');j=d.index('  DTRACE_COEFF_BUF',i)
 d='#include <set>\n#include <tuple>\n'+d[:i]+(f/'pass7.h').read_text()+'\n'+d[i:j]+(f/'slope.inc').read_text()+d[j:]
 p=Z7/'TrQuant.cpp';synced(p,d)
 codec.compile_src(e_base,p,'CommonLib',Z7/'t.o',['-I'+str(A/'CommonLib')]);codec.link(e_base,'DecoderApp',[Z7/'t.o'],Z7/'Read')
def run(k):
 d=cd(k);a,md,s,src=rawinfo(k,True);pr=Z7/'Read';post=np.memmap(d/'post.i16',mode='r',dtype='<i2').reshape(a['n'],a['h'],a['w'])
 err=np.load(d/'rdo.npz')['e'];z=d/'slope.bin'
 if not (d/'slope.json').exists():
    with tempfile.TemporaryDirectory(dir=d)as p:
        p=P(p);y=p/'out.yuv'
        with (p/'errors.bin').open('wb')as fp:
            i=0
            for h,b in block7(k):
                fr,x,v,W,H=h[:5];n=W*H
                fp.write(err[i:i+n].tobytes());fp.write(post[fr,v:v+H,x:x+W].tobytes());i+=n
            assert i==len(err)
        codec.decoded(pr,s,p,md,'exact',y);assert sha(y)==a['reference']
        (p/'slope.bin').replace(z)
        with z.open('rb')as fp:os.fsync(fp.fileno())
        save(d/'slope.json',dict(sha=sha(z),prog=sha(pr)))
 meta=load(d/'slope.json');assert meta['prog']==sha(pr)and sha(z)==meta['sha']
 v=np.fromfile(z,'i4');i=0;l=[]
 for j,(h,q) in enumerate(block7(k)):
    u=v[i:i+9];assert h[:5]==tuple(u[:5]),(k,h[:5],u[:5]);i+=9
    m=u[-1];r=v[i:i+10*m].reshape(m,10);i+=10*m
    assert np.all((abs(q[r[:,0],3])*2-r[:,3]%2)==r[:,2])
    l.append(np.column_stack([r,np.tile([*u[5:],*h[3:9],h[15],h[16],j,h[0]],(m,1))]))
 assert i==len(v)
 x=np.vstack(l);np.save(d/'slopes.npy',x)
 print(k,len(x),flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:build()
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(run,learn+dev7))
