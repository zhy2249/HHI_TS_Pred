"""Independent check of block timing, signed impulse-response bound and the C++ filter implementation."""
import itertools,math,random,json,subprocess,sys,tempfile,re
from pathlib import Path
from fractions import Fraction as F
def pulse(weights,lengths,N,B):
    m,u=divmod(N,B);response=[]
    for j in range(N):
        a=N-1-j
        response.append(sum(w*((1-F(1,L))**a-((1-F(B,L))**(m-1-j//B) if j<m*B else 0))for L,w in zip(lengths,weights)))
    return response
def exhaustive():
    n=0;ties=0
    for ws in [(1,-3,2),(1,1,1),(0,0,0),(-7,4,2)]:
        L=[4,8,16]
        for B in [1,2,4]:
            for N in range(1,10):
                # Exact dyadic arithmetic in a common fixed unit 16^N.
                h=pulse(ws,L,N,B);U=16**N
                expected=sum(abs(x)for x in h)*U
                best=0
                for e in itertools.product((-U,U),repeat=N):
                    a=[0]*3;b=[0]*3
                    for j,y in enumerate(e):
                        for k in range(3):
                            assert a[k]%L[k]==0
                            a[k]+=y-a[k]//L[k]
                        if (j+1)%B==0:
                            z=sum(e[j+1-B:j+1])
                            for k in range(3):
                                assert (B*b[k])%L[k]==0
                                b[k]+=z-B*b[k]//L[k]
                    obs=sum(w*(x-y)for w,x,y in zip(ws,a,b))
                    best=max(best,abs(obs))
                    n+=1
                assert best==expected
                if B==1:assert best==0
                ties+=1
    return dict(paths=n,sharp_families=ties)
def shr(x,p):return (-1 if x<0 else 1)*((abs(x)+(1<<(p-1)))>>p)
def bounded(a,lo,hi):return max(lo,min(hi,a))
def kernels(h):
    src=(h.parent/'Atg9FilterWeights.inc').read_text();banks=[]
    for bank in ['mainWeights','plainWeights','batchWeights']:
        a=src.split(bank+'[40]={')[1].split('};')[0]
        rows=[list(map(int,v.split(','))) for v in re.findall(r'\{([^{}]+)\}',a)]
        assert len(rows)==40
        banks.append(rows)
    return banks
def trace(banks,mode):
    rnd=random.Random(202616)
    glob=[0,0]
    reg=[[[0,0]for _ in range(4)]+[0]for _ in range(20)]
    bat=[[0]*6 for _ in range(20)]
    for j in range(24000):
        if j<10000:
            g,z,r,q,y=13,1,496,511,0
        elif j<18000:
            g,z,r,q,y=13,0,0,0,1
        else:
            g,z,r,q,y=rnd.randrange(20),rnd.randrange(2),rnd.randrange(512),rnd.randrange(512),rnd.randrange(2)
        e=1024*y-2*q-1;idx=g+20*z
        if mode in (43,46):
            b=bat[g];act=b[5]
            b[3]+=e;b[4]+=1
            if b[4]%4==0:
                for i in range(3):b[i]+=b[3]-shr(b[i],1+3*i)
                b[3]=0;b[5]=bounded(shr(sum(w*f for w,f in zip(banks[2][idx],b)),19),-24,24)
        else:
            cell=reg[g];d=2+(q>r)-(q<r);pol=1 if q>=256 else -1
            v=cell[0]+glob+cell[d]+[pol*cell[4]]
            act=bounded(shr(sum(w*f for w,f in zip(banks[int(mode==44)][idx],v)),19),-24,24)
            for key in (0,d):
                for i in range(2):cell[key][i]+=e-shr(cell[key][i],6+3*i)
            for i in range(2):glob[i]+=e-shr(glob[i],3+6*i)
            cell[4]+=pol*e-shr(cell[4],9)
        yield f'{mode} {g} {idx} {r} {q} {y} {act}\n'
def check(header):
    banks=kernels(header)
    bounds=[]
    for j,b in enumerate(banks):
        z=([64,512,8,512,64,512,512]if j<2 else [8,64,512])
        for w in b:
            assert len(z)==len(w)
            bounds.append(1024*sum(abs(s)*a for s,a in zip(w,z)))
    assert max(bounds)+262144<2147483647
    with tempfile.TemporaryDirectory() as root:
        p=Path(root)
        program=p/'test.cpp'
        program.write_text(r'''#include "Atg9Score.h"
#include <iostream>
int main(){
 AtgScore16::State s{}; int m,g,i,r,q,y,d,prior=-1;unsigned count=0;
 while(std::cin>>m>>g>>i>>r>>q>>y>>d){
   if(m!=prior){s=AtgScore16::State{};prior=m;}
   if(s.select(m,g,i,r,q)!=d)return 2;
   s.before=q;
   s.push(m,g,i,r,y);count++;
 }
 std::cout<<count<<" "<<sizeof(s)<<" "<<sizeof(AtgScore16::mainWeights)+sizeof(AtgScore16::plainWeights)+sizeof(AtgScore16::batchWeights)<<std::endl;
}
''')
        subprocess.run(['g++','-O1','-std=c++17','-fsanitize=undefined','-fno-sanitize-recover=undefined','-I'+str(header.parent),program,'-o',p/'test'],check=True)
        stream=''.join(s for m in range(42,47)for s in trace(banks,m))
        z=subprocess.run([p/'test'],input=stream,text=True,capture_output=True,check=True)
        n,live,weight=map(int,z.stdout.split())
        assert n==120000 and live==1212 and weight==1360
    return dict(integer_events=n,storage_bytes=live,tables=weight,maximum=max(bounds),rows=len(bounds))
if __name__=='__main__':
    if not __debug__:raise RuntimeError("assertions required")
    print(json.dumps(exhaustive()|check(Path(sys.argv[1]).resolve()),indent=2))
