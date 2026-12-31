from cell7 import *
def variants():
 return [('ISAG',0),('ISAG',.25),('ISAG',.45),('ISLDW',.10),('ISLDW',.4),('IWJ',.18),('ISXW',.20),('ISLAWJ',.22),('ISLWQJ',.2),('ISDWQ',.25),('IW',.3),('I',.3),('IS',.2),('IDW',.25)]
def actname(k,beta):return k+'_'+str(round(100*beta))
def prepare():
 src=combine([data(k)for k in learn])
 z={actname(k,beta):fit(src,k,beta)for k,beta in variants()}
 np.savez('stencils.npz',**z)
def coefficients(k,tag,v):
 a=np.load(cd(k)/'slopes.npy');r,s,l,h,c,d,e,g,i,u,b,sh,t,n,w,H,qp,last,Q,I,mt,nt,idx,fr=a.T
 S=b*2.**(-sh);P=np.floor(S*l+.5);P2=np.floor(S*(l+1)+.5)
 tab=np.array([int(y)for y in re.findall(r'\d+', (A/'CommonLib/DepQuant.cpp').read_text().split('coeffShiftArray[64] = {')[1].split('}')[0])])
 N=w*H;X=(r%w)*(32//w)+(r//w)*(32//H)
 fields={'S':h//2,'L':i==0,'D':s==0,'A':s<3,'I':I,'G':g==1,'Q':Q>=32,'J':X>=32,'W':last*4>=N,'X':last>=5}
 out=[]
 for name in tag:
    keys=name.split('_')[0]
    j=l-1
    for m,ch in enumerate(keys):j=j+fields[ch].astype('i4')*(8<<m)
    v0=v[name][np.minimum(len(v[name])-1,j)]
    coef=tab[np.minimum(63,l)]+v0
    out.append(np.where(l<=8,np.floor(P+coef*(P2-P)/1024)-c,0).astype('i2')*u)
 return np.column_stack(out).astype('i2')
S7=f/'lattice';S7.mkdir(exist_ok=True)
def build():
 d=(A/'CommonLib/TrQuant.cpp').read_text()
 i=d.index('void TrQuant::invTransformNxN');j=d.index('  DTRACE_COEFF_BUF',i)
 d='#include <set>\n#include <tuple>\n'+d[:i]+(f/'pass7.h').read_text()+'\n'+d[i:j]+(f/'lattice.inc').read_text()+d[j:]
 p=S7/'TrQuant.cpp';synced(p,d)
 codec.compile_src(e_base,p,'CommonLib',S7/'t.o',['-I'+str(A/'CommonLib')]);codec.link(e_base,'DecoderApp',[S7/'t.o'],S7/'Read')
def exact(k,names=None,bank='stencils.npz'):
 d=cd(k);a,md,s,src=rawinfo(k,True);pr=S7/'Read';v=dict(np.load(bank))
 names=list(v) if names is None else names
 D=coefficients(k,names,v);J=len(names)
 with tempfile.TemporaryDirectory(dir=S7)as p:
    p=P(p);y=p/'out.yuv'
    with (p/'steps.dat').open('wb')as fp:
        np.array([J],'i4').tofile(fp);D.tofile(fp)
    codec.decoded(pr,s,p,md,'read',y);assert sha(y)==a['reference']
    raw=np.memmap(p/'out.bin',dtype='<i2',mode='r');start=0;off=0
    vec=np.empty((J,len(np.load(d/'rdo.npz')['e'])),'i2')
    for h,q in block7(k):
        N=len(q);hdr=raw[start:start+12].view('<i4');start+=12
        assert h[:5]==tuple(hdr[:5]),(k,h,hdr)
        b=raw[start:start+N*(J+1)].reshape(J+1,N);start+=b.size
        assert np.array_equal(b[0],q[:,2])
        vec[:,off:off+N]=b[1:]-b[0];off+=N
    assert off==vec.shape[1] and start==len(raw)
 return dict(zip(names,vec))
if __name__=='__main__':
 if 'build'in sys.argv:build()
 if 'fit'in sys.argv:prepare()
 if 'dev'in sys.argv:
    from pair7 import pair
    def assess7(k):
        r=pair(k,exact(k))
        print(k,[round(x['eq'],3)for x in r],flush=True);return r
    with cf.ProcessPoolExecutor(4)as pool:a=list(pool.map(assess7,dev7))
    write('lattice_dev.csv',sum(a,[]))
    for r in zip(*a):print(r[0]['version'],*[round(np.mean([x[k]for x in r]),4)for k in ['eq','post','first','inter']])
