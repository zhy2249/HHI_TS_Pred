from init import *
def fi(d):
 x,y=d['x'].astype(int),d['y'].astype(int);p=d['position'].astype(int);l=d['span'].astype(int)
 z=x+y-2;i=d['state'].astype(int);m=d['mass'].astype(int);o=d['occupied'].astype(int)
 k=d['step'].astype(int);t=d['nz'].astype(int)-1
 g=d['group'].astype(int);a=d['edge'].astype(int)
 diag=np.searchsorted([0,1,2,4,9],z);Q=d['mode'].astype(int);Q=(Q==2).astype(int)*2+d['inter']
 w=d['maxX'].astype(int);h=d['maxY'].astype(int)
 n=d['m'].astype(int);r=m-o
 return {'pos':np.searchsorted([1,2,4,8,16,32,64],p),'k':np.minimum(3,(k-1)//4),'L':np.searchsorted([1,2,4,8,16,32,64],l),'D':diag,'M':m.clip(0,12),'O':o,'R':r.clip(0,9),'s':i,'a':i%2,'b':i//2,'v':np.where(i%2==0,0,1+(i//2)),'y':(k==1).astype(int),'u':t.clip(max=4),'e':a,'g':g-1,'last':(a==2).astype(int),'I':Q,'d':(z<2).astype(int)+(z<5).astype(int),'S':np.searchsorted([3,5,7,9],w+h),'p':np.searchsorted([0,1,2,3,5],l-p),'A':np.searchsorted([1,2,4,8,12],p),'cs':d['ctx'].astype(int),'T':(d['ctx']>=445).astype(int)+(d['ctx']>=837).astype(int),'gt':d['idgt'].astype(int),'C':np.minimum(5,(m+1)//2),'freq':np.searchsorted([0,2,9],z),'B':np.minimum(6,(m-o)),'N':np.minimum((t*4)//(np.where(g==2,(l-1)%16,15)+2-k).clip(min=1),4)}
def run(i):
 d=loadL(i);f=fi(d);n=d['m'].astype(int);r=source()[i];p=100/int(r['bits'])
 T=[]
 for t in ['sig','g1','tail','all']:
  mask={'sig':d['edge']==0,'g1':n>0,'tail':n>1,'all':n>=0}[t]
  y={'sig':n>0,'g1':n>1,'tail':n-2,'all':n}[t][mask].astype(int)
  k=y.max()+1
  old=sumc(d[t if t!='all'else 'cost'][mask])*p
  A={'sig':['cs','cs O','cs a','cs p','cs I','cs L','cs N','cs g','cs u','cs s','v d C','v d M','v D M','v D M O','v D M O I','v D M N'],'g1':['gt','gt s','gt a','gt p','gt N','gt u','gt I','gt O','gt L','B freq last','B freq last a','R D last s','R D last s O','R D last s I','D M s e'],'tail':['gt','gt a','gt s','gt O','gt I','gt L','gt N','R D last s','R D last s O'],'all':['v d M O e','s D M O e','s D M O e I']}[t]
  for name in A:
   u=np.zeros(len(y),int)
   for tag in name.split():
    b=f[tag][mask];u=u*(int(b.max())+1)+b
   a=np.bincount(y+k*u,minlength=(u.max()+1)*k).reshape(-1,k)
   w=a.sum(1);a=a[w>0];w=w[w>0]
   loss=(a*np.log2((w[:,None]+k/2)/(a+.5))).sum()*p
   T.append(dict(i=i,kind=t,cl=name,old=old,n=len(y),states=len(a),local=old-loss))
 return T
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as ex:t=sum(ex.map(run,ids('learn')),[])
 write('pilot',t)
 for k in ['sig','g1','tail','all']:
  s=[a for a in t if a['kind']==k]
  print(k,np.mean([a['old']for a in s]))
  for name in dict.fromkeys(a['cl']for a in s):
   v=[x for x in s if x['cl']==name];print(name,round(np.mean([x['local']for x in v]),4),np.max([x['states']for x in v]))
