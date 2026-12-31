from pairs import *
def cap(x,w):
 order=np.argsort(-x,kind='stable');x=x[order];w=w[order]
 legal=np.where(x>1e-10)[0]
 if not len(legal):return (0.,0.,0.,0.)
 c=np.cumsum(w)[legal];s=np.cumsum(x*w)[legal]
 p=(c/w.sum()).clip(0,1)
 ent=-w.sum()*(p*np.log2(p.clip(1e-100))+(1-p)*np.log2((1-p).clip(1e-100)))
 j=np.argmax(s-ent)
 return s[-1],max(0.,s[j]-ent[j]),c[j]if s[j]>ent[j]else 0.,ent[j]if s[j]>ent[j]else 0.
def run(i):
 f=np.load(data/f'eligible{i}.npz');b,z,d,r=get(i);v,t,h,l,x,y,X,Y,q=z.T;ia=b.off[v]
 m=abs(X)+abs(Y);A=(x*y==0);B=(X*Y==0)
 active=(m==1)|((m==2)&(A!=B));rows=[]
 def mx(a):
  k=np.full(len(b.t),-1.e10);np.maximum.at(k,v,a);return k
 base=b.J[b.choose(b.same&b.local&(b.f<=3))]
 # Same-old-group reference, without regard to whether the transmitted word has any edit addresses.
 for tag,coeff in [('both',[0,4,4]),('unit',[2,0,0]),('all',[2,4,4])]:
  for part in ['full','body','end']:
   valid=active if tag=='all'else (active&(m==(1 if tag=='unit'else 2)))
   loc=[0,1]if part=='full'else [int(part=='end')]
   count=lambda y:(y[:,loc,:]*np.array(coeff)[None,None,:]).sum((1,2))
   a=count(f['a'][b.t])[v];c=count(f['b'])
   ax=valid&np.isin(h>=b.L[ia],loc);bx=valid&np.isin(h>=b.L[q],loc)
   assert np.all(a[ax]>0)and np.all(c[bx]>0)
   for mode in ['free','real']:
    aa=np.ceil(np.log2(np.maximum(1,a)))if mode=='real'else 0.
    cc=np.ceil(np.log2(np.maximum(1,c)))if mode=='real'else 0.
    us=np.maximum(mx(np.where(ax,-d-aa,-1e10)),mx(np.where(bx,-r-cc,-1e10)))-base
    for name,code in [('plain',np.zeros(len(us),int)),('area',b.n),('class',64*np.rint(np.log2(b.n)).astype(int)+b.mode)]:
     res=np.sum([cap(us[code==k],b.w[code==k])for k in np.unique(code)],axis=0)
     rows.append(dict(i=i,group=tag,part=part,detail=mode,scope=name,unmarked=b.factor*res[0],best=b.factor*res[1],use=res[2],tax=b.factor*res[3],cells=len(np.unique(code))))
 return rows
if __name__=='__main__':
 r=[run(i)for i in (range(6)if 'all'in sys.argv else range(4))]
 write('bound',sum(r,[]))
 for t in zip(*r):
  z=t[0]
  if (z['group']=='all'or z['detail']=='real')and z['scope']!='area':print(z['group'],z['part'],z['detail'],z['scope'],np.mean([[s[k]for k in ['unmarked','best','tax']]for s in t],0).round(5))
