from sixteen import *
import numpy as np
import math
D=np.loadtxt(d5/'meta/teacher.txt',dtype=np.int32)
width=np.bincount(D[:,0],minlength=20)
index=np.r_[0,width.cumsum()]
assert index[-1]==354
unit=math.log(2)/64
def sig(name):return work16/(name+'.data')
def writearr(name,v):
 f=sig(name)
 with f.open('wb')as out:out.write(v);out.flush();os.fsync(out.fileno())
def get(part,g):
 p0=work16/(part+str(g)+'.gram')
 with p0.open('rb')as f:
  r=int(np.fromfile(f,dtype='u8',count=1)[0]);k=width[g];n=k*64
  cnt=np.fromfile(f,dtype='u8',count=k*4).reshape(k,4)
  vis,base,d,b0=np.fromfile(f,dtype='f8',count=n*4).reshape(4,n)
  q=np.fromfile(f,dtype='f8')
 assert q.size==n*(n+1)//2
 H=np.zeros((n,n))
 for i in range(n):
  s=i*(i+1)//2
  H[i,:i+1]=q[s:s+i+1];H[:i,i]=q[s:s+i]
 assert int(vis.sum())==int(cnt.sum())
 return r,cnt,vis,base,d,b0,H
def moments():
 v=[]
 for part in ('train','select'):
  a=tab16('metric_'+part);s=tab16('keys_'+part)
  assert len(a)==len(s)==len({r['i']for r in a})
  assert all(f['i']==r['i']and f['regular']==r['regular']and r['src']==co[r['i']]['source'] and co[r['i']]['part']==part for f,r in zip(a,s))
  if part=='select':
   prev={x['i']:x for x in tab15('verified_select')if x['label']=='Arc384'}
   assert all(r['digest']==prev[r['i']]['digest']for r in a)
  for g,k in enumerate(width):
   n,cnt,vis,h,d,b,H=get(part,g)
   u=D[index[g]:index[g+1],7:].ravel()
   def val(x):return x.dot(H@x)
   f=np.diag(H);z=(u@H@u)
   v.append(dict(part=part,g=g,events=n,tables=k,lookups=int(cnt.sum()),width=int((vis>0).sum()),all=k*64,counts=int((f>0).sum()),rows=int((cnt.sum(axis=1)>0).sum()),h=float(f.sum()),sens=z,diag=float(f@(u*u)),base=float(b@u),grad=float(d@u)))
  assert sum(r['events']for r in v if r['part']==part)==sum(int(t['regular'])for t in s)
  print(part,'count',sum(r['lookups']for r in v if r['part']==part),'weighted',sum(r['sens']for r in v if r['part']==part))
 save16('usage',v)
if __name__=='__main__':moments()
