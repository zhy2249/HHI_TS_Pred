from core import *
pics=read(data/'pictures.csv')
def frameinfo(i):
 p=[t for t in pics if int(t['i'])==i]
 b=np.array([int(t['bits'])for t in sorted(p,key=lambda x:int(x['poc']))])
 typ=np.array([t['slice']=='I'for t in sorted(p,key=lambda x:int(x['poc']))]);assert typ[0]and b.sum()==int(rows[i]['whole_bits'])
 return b,typ
def feat(i):
 z=[]
 for a,X,r,q,*u in chunks(i):
  n,h,w=q.shape;I=a[:,5];mts=a[:,7]-5;k=a[:,11];l=a[:,3];m=abs(q).sum((1,2))
  active=(mts>=0);lev=np.where(I==0,4,np.where(m>32,6,np.where(m>6,4,1)));bits=active*(lev>1)*(2+((lev==6)&(mts>=2)))
  z.append(np.c_[a[:,:6],mts,k,m,lev,bits])
 return np.concatenate(z)
def one(i):
 fb,ty=frameinfo(i);fr,w,h,l,cu,I,t,k,m,c,b=feat(i).T
 groups0={'all':fr>=0,'intra':I==1,'inter':I==0,'I':ty[fr],'first':fr==0,'others':fr!=0,'B':~ty[fr]}
 aff=[]
 for key,v in groups0.items():
  y=v&(t>=0)&(c>1)
  den=int(dict(I=fb[ty].sum(),first=fb[0],others=fb[1:].sum(),B=fb[~ty].sum()).get(key,fb.sum()))
  pc=lambda m:100*b[m&y].sum()/den
  aff.append(dict(i=i,case=rows[i]['case'],key=key,ref=den,n=v.sum(),mts=(v&(t>=0)).sum(),pay=y.sum(),bits=b[y].sum(),cap=pc(v),dense=pc(k>=7),deep=pc(k>=16),tier6=pc(c==6),contribution=pct(i,b[y].sum()),fee1=100*y.sum()/den))
 return aff
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:r=sum(ex.map(one,ids()),[])
 write('census',r)
 c=average(r,'census_mean',['key'],['cap','dense','deep','tier6','fee1','contribution'])
 for t in c:
  if t['split']in ['learn','select','eval','L26']:print(t['split'],t['key'],np.round([t[k]for k in ['cap','dense','deep','tier6','fee1','contribution']],4))
