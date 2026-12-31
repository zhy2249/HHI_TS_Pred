from fractions import Fraction as Q
def proof():
 a=[Q(1,2),Q(1,4)];c=[Q(1,4),-Q(1,8)];d=[Q(1),-Q(1)]
 o=[[3,1],[1,2]];w=Q(1,4)
 def mul(A,b):return [sum(x*y for x,y in zip(v,b))for v in A]
 def dot(a,b):return sum(i*j for i,j in zip(a,b))
 oc=mul(o,c);u=w+dot(oc,c)
 M=[[u*d[i]*d[j]-a[i]*oc[i]*d[j]-d[i]*oc[j]*a[j]+a[i]*o[i][j]*a[j] for j in range(2)]for i in range(2)]
 def fee(x):
  y=dot(d,x);z=[c[i]*y-a[i]*x[i]for i in range(2)]
  direct=w*y*y+dot(z,mul(o,z))
  assert direct==dot(x,mul(M,x))and direct>=0
  return direct
 for i in range(-16,17):
  for j in range(-16,17):fee([i,j])
 print('M',M,'charge',*[fee(x) for x in ([1,0],[0,1],[1,1],[1,-1])])
 # An elementary two-coordinate counterexample to independent rounding.
 x=[Q(49,100),Q(49,100)]
 for k in ([0,0],[0,1],[1,0],[1,1]):
  delta=[x[i]-k[i]for i in range(2)]
  print(k,'distance',dot(delta,delta),'weighted',fee(delta))
if __name__=='__main__':proof()

