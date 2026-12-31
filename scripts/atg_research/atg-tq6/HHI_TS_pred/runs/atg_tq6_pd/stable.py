from matched import *
def two(k):
 # Same projected data, only two inverse rules. The other six lanes test rate pressure.
 rows=[]
 for n,(q,b,pos,cost)in enumerate(blocks(k)):
    if q[8] or q[12] or kind(q) is None:continue
    w,h=q[3:5];N=w*h;W=math.sqrt(lam0(q));to=lambda x:x.reshape(h,w).astype(float)
    typ=kind(q);a,base=mat(w,typ[0]),mat(h,typ[1])
    trans=lambda v:(base@v@a.T).ravel()
    idx=scan(h,w);qq=b[:,3]
    G=grid(N,q[5]).astype(float)*math.sqrt(N)/(32*W)
    p=to(b[:,1]);x=trans((to(b[:,0])-p)/W)
    g=pc(p)/W
    if np.ptp(g)<1e-9:continue
    u=trans(g-g.mean());u[0]=0
    if np.linalg.norm(u)<1e-8:continue
    u/=np.linalg.norm(u)
    for tag in ['real','mirror']:
        if tag=='mirror':u=u*((-1.)**(np.arange(N)%w))
        i,c,si,t,sg=sweep(u)
        if si<1e-10:t[:]=0;t[1 if i!=1 else w]=1
        reflected=x-2*(x@t)*t
        assert abs(reflected@reflected-x@x)<1e-6
        X=np.tile(np.vstack((x,reflected)),(4,1))
        X[3,i]*=-1
        for tau in ([1.,.8,1.25]if tag=='real'else [1.]):
            out=evaluate(X/np.sqrt(tau),idx,qq!=0,G/np.sqrt(tau),1023)
            for m,arr in enumerate(out):
                assert np.max(abs(arr[1,:]-arr[3,:]))<1.e-6
                init=arr[0].min()
                stay=arr[0,:7].min();flip=arr[1,7];delta=init-min(stay,flip)
                rows.append(dict(num=n,poc=q[0],control=tag,tau=tau,mode=names[m],odims=int(q[15]==0 and q[11]==0),w=w,h=h,
                            stay=init-stay,turn=init-flip,net=delta,used=int(flip<stay),o=arr[0].argmin(),best=7 if flip<stay else arr[0,:7].argmin(),init=init,orig7=arr[0,7],i=i))
 write(here/'capture'/k/'stable.csv',rows)
def summarize():
 data=[];timeline=[];ex=[]
 for k in paths:
    R=csvread(here/'capture'/k/'stable.csv');s=100/label(k)['bits']
    for tag,tau in [('real',1.),('mirror',1.),('real',.8),('real',1.25)]:
        for mod in names:
            m=[r for r in R if r['control']==tag and float(r['tau'])==tau and r['mode']==mod]
            yy=np.array([float(r['net'])for r in m]);no=np.array([float(r['stay'])for r in m]);yes=np.array([float(r['turn'])for r in m])
            opt=(yy>1e-7).sum();loss=(yy<-1e-7).sum()
            if mod=='last'and tau==1.:
                candidate=next(v for v in csvread('readout.csv')if v['title']==label(k)['title'] and int(v['frames'])==label(k)['frames']and v['guide']=='gradient'and v['control']==('true'if tag=='real'else'mirror')and v['rule']=='static'and v['pop']=='all')
                assert abs(yy.sum()*s-float(candidate['net']))<1.e-7
                if tag=='real':
                    for j in [np.argmax(yy),np.argmin(yy)]:ex.append(dict(**label(k),**m[j]))
                for v in set(int(t['poc'])for t in m):
                    ids=[i for i,t in enumerate(m)if int(t['poc'])==v]
                    timeline.append(dict(**label(k),control=tag,poc=v,n=len(ids),positive=int((yy[ids]>1.e-7).sum()),negative=int((yy[ids]<-1.e-7).sum()),net=s*yy[ids].sum()))
            surcharge=lambda b:s*np.maximum(no,yes-b).sum()
            data.append(dict(**label(k),control=tag,pressure=tau,rule=mod,n=len(m),active=int((yes>no).sum()),win=opt,loss=loss,net=s*yy.sum(),plus=s*np.maximum(yy,0.).sum(),minus=s*np.maximum(-yy,0.).sum(),fixed=s*no.sum(),fee05=surcharge(.5),fee1=surcharge(1.),fee2=surcharge(2.),bits_net=yy.sum()))
 write('stability.csv',data);write('detail_frames.csv',sorted(timeline,key=lambda v:(v['title'],v['frames'],v['control'],v['poc'])));write('examples.csv',ex)
 for r in data:
    if (r['rule']=='last'or r['pressure']==1 and r['control']=='real'):print(r['title'][:3],r['frames'],r['control'][:2],r['pressure'],r['rule'],r['active'],r['win'],r['loss'],*[round(float(r[x]),5)for x in ['net','fee05','fee1','fee2']])
if __name__=='__main__':
 if 'calc'in sys.argv:
    with cf.ProcessPoolExecutor(3)as p:list(p.map(two,paths))
 summarize()
