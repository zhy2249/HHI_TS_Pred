from masks7 import *
def prices(ds):
 x,w=ds;a=x['a'];l=x['l'];pos=x['x'];u=x['u'];m=a[:,5];gx=a[:,10];H=a[:,8];idx=np.arange(len(a))
 j=np.arange(4)[None,:];v=((1-H[:,None])*2+(l>1));size=a[:,3]*a[:,4]
 ctx=lambda q:(q*(l>0)*w[:,None])
 def totals(q):return np.bincount(v.ravel(),ctx(q).ravel(),minlength=4)
 def estimate(k):
    rr=u[idx,k,:];sel=j<k[:,None];G=totals(sel);T=totals(rr*sel)
    f=T/np.maximum(G,1.e-9);f=f.clip(.01,.99)
    return np.sum(G+T*np.log2(f)+(G-T)*np.log2(1-f)),f
 baseline,prob=estimate(m)
 info=dict()
 def evaluate(name,k):
    g,q=estimate(k)
    info[name]=(g-baseline,np.average((2**k-1)/(2**m-1),weights=w))
 evaluate('none',gx*0);evaluate('strong',gx)
 for i in [1,2,3]:evaluate('cap'+str(i),np.minimum(m,i))
 gains=np.cumsum(u*np.log2(prob[v]/(1-prob[v]))[:,None,:]+(1+np.log2(1-prob[v]))[:,None,:],2)
 stack=np.stack([np.zeros(len(m))]+[gains[:,j,j-1]for j in range(1,5)],1)
 area=np.log2(size).astype('i4')-4;P=a[:,12];Q=a[:,9];Y=a[:,13]
 inp={'m':(m-1,4),'g':(gx,5),'i':(H,2),'s':(np.minimum(3,area//2),4),'l':(np.minimum(3,P//4),4),'p':(Q>=32,2),'q':(Q//12,6),'a':(l[:,0]>=4,2),'t':(a[:,15]!=0,2),'r':(Y*8>size,2),'d':(pos[:,0]==0,2),'v':(pos[:,0]>8,2),'n':(Y>=8,2),'f':(a[:,0]==0,2),'z':(pos.max(1)>16,2)}
 def encode(keys):
    code=0;N=1
    for i in keys:code=code*inp[i][1]+inp[i][0].astype('i4');N*=inp[i][1]
    return code,N
 return m,w,stack,encode,evaluate,info
def score(src,tgt,tags):
 m,w,stack,enc,report,book=src
 u,N=enc(tags)
 cost=np.stack([np.bincount(u,w*stack[:,i],minlength=N)for i in range(5)],1)
 count=np.bincount(u,w,minlength=N)
 cap=np.minimum(m,4)
 t=tags
 basis=np.bincount(u,m*w,minlength=N)/(count+1.e-9)
 price=np.where(np.arange(5)>np.round(basis[:,None]),-999.,cost)
 win=(price+np.arange(5)*1.e-6).argmax(1)
 report(t,np.minimum(m,win[u]))
 m2,w2,_,encode2,report2,_=tgt
 report2(t,np.minimum(m2,win[encode2(t)[0]]))
if __name__=='__main__':
 tr=prices(loadset(learn));dv=prices(loadset(dev7))
 for tag in ['mg','mgi','mgis','mgil','mgia','mgiz','mgisq','mgisr','mgizt','mgiqz','mgisl','mgisd','mgisv','mgilp','mgilq','mgiaf','mgisla','mgisdr','mgilapq','mgisqza','mgizqt','mgisaz','mgisqzadvl']:
    score(tr,dv,tag)
 rows=[]
 for tag,(est,sy)in tr[-1].items():
    rows.append(dict(tag=tag,fit=est,combinationsFit=sy,dev=dv[-1][tag][0],combinationsDev=dv[-1][tag][1]));print(tag,round(est,5),np.round(dv[-1][tag],5))
 write('peel.csv',rows)
