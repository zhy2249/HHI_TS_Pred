"""Independent finite exhaustive and integer test of the S14 price and calibration lemmas."""
from itertools import product,combinations,combinations_with_replacement
from pathlib import Path
import sys,json,math,random,subprocess,tempfile
def dp(P,limit):
    # No empty levels need to be represented. Left-cumulative minima include the current label.
    m=len(P[0])
    values=[[0]*m for _ in range(limit)]
    for price in P:
        nxt=[]
        for k in range(limit):
            previous=math.inf;line=[]
            for j,z in enumerate(price):
                if k:previous=min(previous,values[k-1][j])
                line.append(z+min(previous,values[k][j]))
            nxt.append(line)
        values=nxt
    return [min(row)for row in values]
def exhaustive():
    grid={m:list(combinations_with_replacement(range(m),m))for m in range(1,5)}
    num=0
    for flat in product(range(3),repeat=9):
        P=[flat[i:i+3]for i in (0,3,6)]
        brute=[(sum(P[i][y] for i,y in enumerate(f)),f)for f in grid[3]]
        target=[min(cost for cost,f in brute if len(set(f))<=k)for k in (1,2,3)]
        assert dp(P,3)==target
        for cost,f in brute:
            if cost!=target[-1]:continue
            B=sorted((sum(max(row)-row[v]for row,b in zip(P,f)if b==v)for v in set(f)),reverse=True)
            for k,val in enumerate(target,1):
                assert val-target[-1]<=sum(B[k:])
                best=10**9
                for cut in combinations(range(3),k):
                    close=[min(cut,key=lambda t:(abs(t-u),t))for u in f]
                    assert list(close)==sorted(close)
                    envelope=sum(max(row[v]for v in range(3)if abs(v-u)<=abs(z-u))-row[u]for row,u,z in zip(P,f,close))
                    best=min(best,envelope)
                assert val-target[-1]<=best
        num+=1
    attained=0
    for n in range(1,10):
        P=[[int(i!=j)for j in range(n)]for i in range(n)]
        assert dp(P,n)==list(reversed(range(n)));attained+=n
    return dict(exhaustive_matrices=num,sharp_cases=attained)
def integers():
    A=2048*256+32768;B=2048*256*48;C=2048*256*48*48+1048576
    U=23*2048*1023;V=U*48+1048576
    detmax=A*C
    largest=16*max(C*U+B*V,A*V+B*U)+detmax//2
    assert largest<2**63
    return dict(bound=largest,signed_limit=2**63-1)
def stepper():
    rnd=random.Random(14987)
    entry=[];checks=0
    a=b=c=d=e=n=0;slope=16;bias=0
    def rnddiv(p,q):return (1 if p>=0 else -1)*((abs(p)+q//2)//q)
    def clamp(x,y,z):return max(y,min(z,x))
    for i in range(24001):
        if i<2048:r,x,y=0,-48,1
        elif i<4096:r,x,y=511,48,0
        elif i<6144:r,x,y=256,48,i%2
        else:r,x,y=rnd.randrange(512),rnd.randrange(-144,145),rnd.randrange(2)
        s=clamp(x,-48,48)
        out=clamp(rnddiv(bias+slope*s,16),-48,48)
        mu=2*r+1;w=(mu*(1024-mu)+512)//1024;res=1024*y-mu
        a+=w;b+=w*s;c+=w*s*s;d+=res;e+=res*s;n+=1
        if n%64==0:
            A=a+32768;C=c+1048576;u=23*d;v=23*e+1048576;det=A*C-b*b
            assert det>0
            slope=clamp(rnddiv(16*(A*v-b*u),det),0,24);bias=clamp(rnddiv(16*(C*u-b*v),det),-192,192)
            if n==1024:
                a,b,c,d,e=[(-1 if v<0 else 1)*(abs(v)//2)for v in [a,b,c,d,e]];n=0
        entry.append((r,y,x,out,a,b,c,d,e,n,slope,bias));checks+=1
    return entry
def execute(hdr):
    q=exhaustive()|integers()
    with tempfile.TemporaryDirectory()as z:
        path=Path(z);src=path/'verify.cpp'
        src.write_text(r'''#include "Atg9Calibration.h"
#include <iostream>
int main(){
 AtgJoint14::Calibrator cal;
 int r,y,s,out,beta,alpha,count; long long a,b,c,d,e;
 int n=0;
 while(std::cin>>r>>y>>s>>out>>a>>b>>c>>d>>e>>count>>beta>>alpha){
    if(cal.output(s)!=out)return 2;
    cal.commit(r,y,s);
    if(cal.a!=a||cal.b!=b||cal.c!=c||cal.d!=d||cal.e!=e||cal.count!=unsigned(count)||cal.slope!=beta||cal.intercept!=alpha)return 3;
    ++n;
 }
 std::cout<<n<<std::endl;
}
''')
        subprocess.run(['g++','-std=c++17','-O1','-fsanitize=undefined','-fno-sanitize-recover=undefined','-I'+str(hdr.parent),src,'-o',path/'check'],check=True)
        entries=stepper()
        cp=subprocess.run([path/'check'],input=''.join(' '.join(map(str,v))+'\n'for v in entries),text=True,check=True,stdout=subprocess.PIPE)
        q['state_tests']=int(cp.stdout);assert q['state_tests']==len(entries)
    return q
if __name__=='__main__':
    if not __debug__:raise RuntimeError("assertions required")
    print(json.dumps(execute(Path(sys.argv[1]).resolve()),indent=2))
