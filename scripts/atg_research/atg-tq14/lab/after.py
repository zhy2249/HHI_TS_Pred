"""Visible residual counts only. No entropy coder or estimator is called."""
from pairs import *
def stats(a,w,h,nonsep):
 n=len(a);last=int(np.flatnonzero(a)[-1]);cap=28*n//16;state=0;seen=np.full((n,6),-1,'i4')
 if nonsep:
  lookup=np.arange(n)[:,None]+np.arange(1,6);lookup[lookup>=n]=-1
 else:lookup=stencil(int(w),int(h))[1]
 m=np.minimum(a,8+(a%2));z=np.r_[m,0][lookup]
 S=np.minimum(5,(z.sum(1)+1)//2);G=np.minimum(6,z.sum(1)-(z!=0).sum(1))
 for j in range(last//16,-1,-1):
  end=j*16;yes=bool(j==0 or np.any(a[end:end+16]));had=False
  for k in range(min(end+15,last),end-1,-1):
   v=int(a[k]);implicit=int(k==last or j>0 and k==end and not had);flag=int(yes and cap>=8)
   seen[k]=[int(yes),flag,state,implicit if flag else -1,S[k]if flag and not implicit else -1,G[k]if flag and v and k<last else -1]
   if flag:cap-=1-implicit+min(7,v)
   if v:had=True
   state=2*(state%2)+(state//2^(v%2))
 return seen,cap,state
def one(i):
 b,z,d,r=get(i);v,t,h,l,x,y,X,Y,q=z.T
 x0,o,L,w0,d0,p,I,ty,n=inp(i);u,e,j=coords(L)
 cases={};cache0={}
 header=np.load(data/f"size{i}.npz")["meta"];assert np.array_equal(b.t,header[:,0])
 table=[]
 for pos,(a0,tt,high,low,x1,y1,x2,y2,k)in enumerate(z):
  if tt not in cases:
   val=np.zeros(n[tt],int);val[:L[tt]+1]=abs(o[e[tt]-L[tt]:e[tt]+1])
   W,H=header[a0,2:4].astype(int);assert W*H==n[tt];src=(W,H,1<=ty[tt]<=3)
   cases[tt]=(val,src,stats(val,*src))
  base,src,(g1,fee,state)=cases[tt]
  key=(tt,high,abs(x2),abs(y2))
  if key not in cache0:
   vec=base.copy();vec[high]=abs(x2);vec[low]=abs(y2)
   g2,f2,s0=stats(vec,*src)
   assert state==s0==b.s[k]
   assert low//16==high//16 and abs(x1)+abs(y1)==abs(x2)+abs(y2)
   rem=low//16*16;diff=g1!=g2
   assert not np.any(diff[:low,2])
   cache0[key]=(fee==f2,not np.any(diff[:low,[0,1,3,4,5]]),not np.any(diff[:rem,[0,1,3,4,5]]),rem>0,low//4==high//4)
  table.append(cache0[key])
 w,f,g,has,four=np.array(table).T;sameL=L[t]==b.L[q];sameK=b.dk[q]==0
 rows=[]
 for label,c in [('all',t>=0),('preserveL',sameL),('Kchange',~sameK),('Kfix',sameK),('nonfirstCG',has),('quad',four),('quadL',four&sameL)]:
  for name,sel in [('any',c),('balance',c&w),('future',c&w&f),('over',c&w&g)]:
   if not sel.any():continue
   weight=b.w[v[sel]];delta=abs(r[sel]);v0=weight.sum()
   rows.append(dict(i=i,where=label,test=name,pairs=int(sel.sum()),w=v0,tu=len(np.unique(t[sel])),over1=float(weight@(delta>1)/v0),meanR=float(weight@delta/v0),fraction=float(v0/b.w[v[c]].sum())))
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3)as e:z=list(e.map(one,range(6)))
 write('after',sum(z,[]))
 for k in ['all','Kchange','Kfix','nonfirstCG','quadL']:
  for t in ['any','balance','future','over']:
   q=[x for p in z for x in p if x['where']==k and x['test']==t]
   print(k,t,sum(y['pairs']for y in q),np.round([sum(y[k1]*y['w']for y in q)/max(1e-10,sum(y['w']for y in q))for k1 in ['over1','meanR']],5))
