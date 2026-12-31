from matched import *
def compute(k):
 src=(here/'matched.py').read_text();a=src.index('def run(');b=src.index('def summary')
 s=src[a:b].replace('def run(k):','def bank(k):').replace('table=[];valid','data=[];table=[];valid')
 i=s.index('            for m,G in enumerate(out):')
 s=s[:i]+'''            data.append((n,q[0],int(v=='DCT2'),tag,name,out[1]))
 return data
'''
 a={};exec(s,globals(),a);return a['bank'](k)
def bestv(C):
 # subset DP. Obtain all costs of f(sigma)=a on S, f=0 outside S.
 n=len(C);T=128
 def subsets(M):
    w=np.full((n,T),np.inf)
    for j in range(7):
        t=1<<j
        w[:,t:2*t]=np.minimum(w[:,:t],M[:,j+1,None])
    return w
 Z=subsets(C[:,0,:]);base=np.min(C[:,0,:],1)
 B=np.minimum(Z[:,::-1],C[:,0,0:1])
 allrows=np.zeros((n,7*T))
 for j in range(1,8):allrows[:,(j-1)*T:j*T]=base[:,None]-np.minimum(B,subsets(C[:,j,:]))
 assert np.abs(allrows[:,0]).max()<1e-7
 return allrows
def selected(i):
 code=int(i%128);w=1+i//128
 return [w if h>0 and (code>>(h-1))&1 else 0 for h in range(8)]
def gain(C,f):
 m=np.stack([C[:,v,j]for j,v in enumerate(f)],axis=1)
 return C[:,0].min(1)-m.min(1)
def analyze():
 with cf.ProcessPoolExecutor(3)as p:stock=dict(zip(paths,p.map(compute,paths)))
 out=[];com=[];frames=[];group=[]
 for kind in ['gradient','pair']:
    for mode in ['true','mirror']:
        X={};Q={};angles={};obs={}
        for k in paths:
            d=[v for v in stock[k]if v[3]==kind and v[4]==mode]
            C=np.array([v[-1]for v in d]);cols=np.array([v[:3]for v in d])
            obs[k]=(C,cols)
            X[k]=bestv(C)
            for j in range(0,896,53):
                assert np.max(abs(X[k][:,j]-gain(C,selected(j))))<1e-7
            Z=C[:,0,:];choice=Z.argmin(1)
            for h in range(8):
                a=choice==h
                group.append(dict(**label(k),guide=kind,ctrl=mode,index=h,occupation=a.sum(),expense=(np.partition(Z[a],1,axis=1)[:,1]-Z[a].min(1)).sum()))
            Q[k]=X[k].sum(0)/label(k)['bits']
            angles[k]=np.argmax(Q[k])
        for k in paths:
            others=[t for t in lb if t!=k];idx=np.argmax(sum(Q[w]for w in others))
            opts={'dense':list(range(8)),'static':[0]*7+[4],'train':selected(idx),'ideal':selected(angles[k])}
            C,col=obs[k];scale=100/label(k)['bits']
            for rule,f in opts.items():
                costs=np.stack([C[:,v,j]for j,v in enumerate(f)],axis=1)
                G=gain(C,f)
                assert abs(G.sum()*scale-next(float(r['net'])for r in csvread('matched_summary.csv')if r['title']==label(k)['title']and int(r['frames'])==label(k)['frames']and r['phase']==mode and r['model']=='last'and r['guide']==kind and r['basis']=='all'))<1e-6 if rule=='dense' else True
                ids=costs.argmin(1);ratio=np.array(f)[ids]
                for scope,mask in [('all',np.ones(len(G),bool)),('DCT2',col[:,2]==1),('other',col[:,2]==0)]:
                    a=G[mask]
                    v=dict(**label(k),guide=kind,control=mode,rule=rule,map='a'+''.join(map(str,f)),pop=scope,n=len(a),chosen=int(np.count_nonzero(ratio[mask])),net=a.sum()*scale,positive=int((a>1e-7).sum()),negative=int((a<-1e-7).sum()),win=np.maximum(a,0.).sum()*scale,loss=np.maximum(-a,0.).sum()*scale,
                           first=(G[mask&(col[:,1]<=16)]).sum()*scale,rest=(G[mask&(col[:,1]>16)]).sum()*scale)
                    out.append(v)
                    if scope=='all' and mode=='true':print(k.split('_s')[0],kind,rule,v['map'],v['chosen'],*(round(v[z],5)for z in ['net','win','loss','first','rest']))
                if rule=='train'and mode=='true':
                    for j in np.unique(col[:,1]):
                        m=col[:,1]==j;frames.append(dict(**label(k),guide=kind,poc=j,n=int(m.sum()),net=scale*G[m].sum()))
                    for j in [np.argmax(G),np.argmin(G)]:
                        com.append(dict(**label(k),guide=kind,index=int(col[j,0]),poc=int(col[j,1]),map='a'+''.join(map(str,f)),best_old=int(np.argmin(C[j,0])),best_new=ids[j],gain=G[j],**{'original'+str(i):C[j,0,i]for i in range(8)},**{'admissible'+str(i):costs[j,i]for i in range(8)}))
 write('readout.csv',out);write('gate_frames.csv',frames);write('syndrome.csv',group);write('extremes.csv',com)
if __name__=='__main__':analyze()
