from circle import *
import re
@lru_cache(None)
def scan(h,w):
 def coords(h,w):
    return [(y,x)for j in range(h+w-1)for x in range(w)for y in (j-x,)if 0<=y<h]
 return np.array([(4*a+u)*w+4*b+v for a,b in coords(h//4,w//4)for u,v in coords(4,4)],dtype=np.int32)
@lru_cache(None)
def grid(N,Q):
 t=(N.bit_length()-1)
 adj=t%2
 q=Q+1;inv=[[40,45,51,57,64,72],[57,64,72,80,90,102]][adj][q%6]
 shift=7-q//6-5+(t//2)+adj
 d=(np.arange(2050,dtype='i8')*(inv<<max(0,-shift))+(1<<max(0,shift))//2)>>max(0,shift)
 d[:64]=((1024-tweak)*d[:64]+tweak*d[1:65])>>10
 return np.minimum(d,32767)
tweak=np.array([0,63,31,21,15,12,10,9,7,7,6,5,5,4,4,4,3,3,3,3,3,3]+[2]*10+[1]*32)
def check():
 source=root/'source/Lib/CommonLib'
 vals=[int(x)for x in re.search('coeffShiftArray.64. = .([^}]+)',(source/'DepQuant.cpp').read_text())[1].replace(' ','').split(',')]
 assert np.array_equal(vals,tweak),(vals,tweak)
 results=[]
 for k in dev+test:
    N=M=T=0;d1=d2=err=0.
    for (h,b),(actual,_,_,_) in zip(word(k),blocks(k),strict=True):
        p,x,y,w,t,Q,L=h[:7];order=scan(t,w);assert np.array_equal(order,b[:,6])
        a=b[order,3];assert L==np.where(a)[0][-1]
        state=0;s2=0;indices=[]
        for q in (int(x) for x in a[::-1]):
            assert state==s2
            indices.append(0 if q==0 else 2*abs(q)-(state&1))
            state=(587280912>>((state<<3)+4*(q&1)))&15
            s2=((s2&1)<<1)^((s2>>1)^(q&1))
        N+=len(a);M+=np.count_nonzero(a)
        ref=b[order,4]
        rec=np.sign(a)*grid(t*w,Q)[indices[::-1]]
        assert np.array_equal(rec,ref),(k,h,np.count_nonzero(rec!=ref),rec[:4],ref[:4])
        if not actual[11] and actual[16]==0 and h[15]==0 and h[8]==0 and not h[12]:
            z=b[:,4]*math.sqrt(w*t)/32
            got=D(b[:,2].reshape(t,w).astype(float));T+=len(a)
            d1+=z@z;d2+=got@got;err+=np.sum((got-z)**2)
    results.append(dict(**label(k),coeff=N,nonzero=M,mismatch=0,dct_like=T,relative_mse=err/d1 if d1 else''))
    print(k,N,M,err/d1 if d1 else 0)
 write('grid.csv',results)
if __name__=='__main__':check()
