from codes import *
from itertools import product
from pathlib import Path
import math,csv
from fractions import Fraction as F
def check():
    # Delta rules. Dynamic min cost over paths, ignoring trivial identical labels.
    rows=[];m=[[0 if a and a==b else 99999 for b in range(4)] for a in range(4)]
    for k in range(1,1025):
        mm=[]
        for source in range(4):
            level=[99999]*4
            for s in range(4):
                for e in (0,1):
                    t=tr(s,e)
                    level[t]=min(level[t],m[source][s]+(1 if s&1 else 4*e))
            if source==0:level[1]=min(level[1],4)
            mm.append(level)
        m=mm
        ans=min(16,min(m[a][rot(C1[a],k)] for a in range(4)))
        assert ans==min(9,(k+1)//2)
        if k<=13:assert table(k,1)[0][0]==ans
        if k<=20 or k in (32,64,128,256,512,1024):
            rows.append([k,ans,min(16,min(m[a][rot(C2[a],k)]for a in range(4)))])
        for a in range(4):
            assert (a^C1[a])==C2[a]
            assert C1[C2[a]]==a
    for f in product(range(4),repeat=4):
        for s in range(4):
            for t in (0,1):
                x=rot(f[s],t);s2=x^1
                assert tr(x,0)^tr(x,1)==1 and tr(1,0)==2 and tr(2,1)==0
    for n in range(1,8):
        for k in range(1,7):
            for a in (0,1):
                for parity in (0,1):
                    levels=[l for l in range(1,30) if l%2==parity]
                    if parity==0:levels.append(0)
                    v=lambda x:0 if not x else 2*x-a
                    m=(k+a)//2
                    b=max(parity,m-((m^parity)&1))
                    assert min((v(x)-k)**2 for x in levels)==min((v(x)-k)**2 for x in [b,b+2])
    # Test exact sum and discrete projection against all floor / ceil choices.
    checks=0
    for n in range(1,8):
      for first in (0,1):
        for a in range(n-first+1):
          v=[-13]*first+[5]*a+[0]*(n-first-a)
          for D in [2,5,8,17,34,65,128,279]:
            vals=[F(D*(n*(f-7)-sum(v)),128*n) for f in v]
            T=-((7*D*n+64)//128)
            floors=[math.floor(x) for x in vals]
            rem=[x-y for x,y in zip(vals,floors)]
            result=floors.copy()
            for i in sorted(range(n),key=lambda i:-rem[i])[:T-sum(floors)]:result[i]+=1
            assert sum(result)==T
            c=sum((a-b)**2 for a,b in zip(result,vals))
            for choice in product([0,1],repeat=n):
               if sum(choice)+sum(floors)!=T:continue
               assert sum((a-b)**2 for a,b in zip(choice,rem))>=c
            checks+=1
    with open('distance.csv','w',newline='')as fp:
        wr=csv.writer(fp,lineterminator='\n');wr.writerow(['K','twist','other']);wr.writerows(rows)
    print('distance DP verified for 1..1024, direct enumeration up to 13, integer allocations checked',checks)
if __name__=='__main__':check()
