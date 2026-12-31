from run import *
def test(i):
 b=Batch(i);z=[]
 for st in (3,1):
  a,m,s,y=b.solve(style=st,rate='conditional',trace=True)
  pos=b.e-b.l;f=pos+(b.l>0);t=b.l>0
  x=b.x[pos]/b.d; wt=b.w*b.d**2*100/b.B
  for name,mask in [('single',~t),('dc',t),('q1=0',t&(m[f]==0)),('q1odd',t&(m[f]%2==1)),('q1even',t&(m[f]>0)&(m[f]%2==0))]:
   for bit in range(4):
    v=mask&(s[pos]==bit)
    ix=v&(m[pos]==1);cell=m[pos].clip(0,5);d=abs(x)-y[pos]/b.d
    err=x-np.sign(b.x[pos])*y[pos]/b.d
    z.append(dict(i=i,st=st,group=name,bit=bit,n=v.sum(),w=wt@v,zero=wt@(v&(m[pos]==0)),mass=wt@ix,mean=wt@(ix*d),sgn=wt@(v*err*np.sign(b.x[f])),k2=wt@(v&(m[pos]>=2)),x2=wt@(v*(m[pos]>=2)*d)))
 return z
if __name__=='__main__':
 z=sum([test(i)for i in ids('learn')],[]);write('dc_fit',z)
 for g in ['single','dc','q1=0','q1odd','q1even']:
  for h in range(4):
   y=[q for q in z if q['group']==g and q['bit']==h and q['st']==3]
   v=lambda k:np.mean([q[k]for q in y])
   if v('w')>0: print(g,h,np.round([v('w'),v('zero')/v('w'),v('mass'),v('mean')/(v('mass')+1e-10),v('x2')/(v('k2')+1e-10),v('sgn')/v('w')],3))
