from fractions import Fraction as R
from random import Random
from itertools import product
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def test():
 gen=Random(20261229)
 count=0
 for n in (1,3,6):
  for mask in product((0,1),repeat=n):
   h=[R(0),R(0)];u=[R(0),R(0)];g=[R(0),R(0)]
   z=[R(1,2),-R(1,4)];s=[1,-1];beta=R(1,8)
   for stage in mask:
    y=gen.randrange(2)
    x=[R(gen.randrange(-8,9),8)for j in g]
    d=[R(gen.randrange(-8,9),8)for j in g]
    a=[R(gen.randrange(256),256)for j in g]
    lam=[R(gen.randrange(-5,11),4)for j in g]
    v=[R(gen.randrange(-8,9)+y,16)for j in g]
    delta=dot([d[j]+(1-stage)*beta*s[j]*z[j] for j in (0,1)],[x[j]+stage*z[j]+h[j]for j in (0,1)])-dot(d,[x[j]+u[j]for j in (0,1)])
    parts=sum(d[j]*(stage-g[j])*z[j]+(1-stage)*beta*s[j]*z[j]*(x[j]+u[j]-g[j]*z[j])for j in (0,1))
    assert delta==parts
    for j in (0,1):
     h[j]=a[j]*h[j]+(1-a[j])*(v[j]-lam[j]*(x[j]+stage*z[j]))
     u[j]=a[j]*u[j]+(1-a[j])*(v[j]-lam[j]*x[j])
     g[j]=a[j]*g[j]+(1-a[j])*lam[j]*stage
     assert h[j]==u[j]-g[j]*z[j]
    count+=1
 print(count,'rational response identities checked')
 # The greedy parity transformation is invertible for every full basis of a short packet.
 def independent(chosen):
  v={0}
  for x in chosen:
   if x in v:return False
   v|={a^x for a in v}
  return True
 from itertools import combinations
 bases=0
 for n in (1,2,3,4):
  for rows in combinations(range(1,1<<n),n):
   if independent(rows):
    views={tuple((m&x).bit_count()%2 for m in rows)for x in range(1<<n)}
    assert len(views)==1<<n;bases+=1
 print(bases,'complete small parity bases checked')
if __name__=='__main__':test()
