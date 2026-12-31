from obs import *
from functools import lru_cache
ACTIONS=np.asarray(list(itertools.product([0,-1,1],[0,-1,1,2],[0,-1,1])))
factors=['P','T','Q','PTQ','E','PTQE']
masks={z:np.where(np.all(((ACTIONS==0)|np.array([c in z for c in 'PTQ'])),axis=1))[0]for z in factors}
single=['prior','previous','shape','coding','extent','Ldir','dq','density','mass','total','count','axis','excess','CS','wire','dummy']
def subset(k):
 a=split(k)
 return a[a['L']>=3]
def layout(a):
 n=len(a);A=a['w']*a['h'];L=a['L']
 return np.column_stack([np.ones(n),(np.log2(A)-6)/2,np.log2(a['w']/a['h'])/2,
    np.log2(L/4)/2,np.sign(a['Lx']*a['h']-a['Ly']*a['w']), (a['Qcu']-36.)/5,a['sbt'],a['merge'],a['st']&1 if a['st'].dtype.kind=='i'else a['st']%2,a['st']//2])
def alternate(a):
 z=names(a)
 z['dummy']=np.roll(z['wire'],1)
 return z
def tx(s,idx):return ((s&1)<<1)^((s>>1)^(idx&1))
def rates(a,b):
 # Triad probability on 3 nominal symbols. The prefix entrance is held fixed on all alternatives.
 # The probability for a slot at j is frozen before that slot as a function of the entrance context.
 tr=layout(a);te=layout(b);Y=np.stack([np.abs(a['q'+str(i)])for i in range(3)],axis=1)
 labels,tests=alternate(a),alternate(b)
 out={s:[]for s in ['none']+single}
 for j in range(3):
    for g in [0,1]:
        sel=Y[:,j]>=g
        v=(Y[sel,j]>g).astype(float)
        w=lr(tr[sel],v,tau=5.0);off=tr[sel]@w;raw=te@w
        out['none'].append(prob(raw))
        for name in single:
            lc=labels[name][sel];codeb=tests[name];K=max(max(lc),max(codeb))+1
            # shrink towards frozen baseline, then remove the common intercept
            delta=np.zeros(K)
            for it in range(8):
                p=prob(off+delta[lc])
                den=np.bincount(lc,p*(1-p),minlength=K)+16
                delta+=(np.bincount(lc,v-p,minlength=K)-16*delta)/den
            delta-=np.mean(delta[lc]);out[name].append(prob(raw+delta[codeb]))
 return {m:np.stack(z,1).reshape(len(b),3,2) for m,z in out.items()}
def gridset(a):
 # smallest coding cost at levels >=2 within each parity. The remaining offset affects only level one.
 N=len(a);V=np.stack([grid(int(v['h']*v['w']),int(v['Q']))*np.sqrt(v['h']*v['w']/v['lam'])/32 for v in a])
 return V
def prepare_cost(a,template='contrast'):
 N=len(a);bank=gridset(a)
 y=np.stack([a['y'+str(i)]for i in range(3)],1)
 f=dict(contrast='p',pair='b',detail='d')[template]
 v=np.stack([a[f+str(i)]for i in range(3)],1)
 if f=='b':v[a['paired']!=1]=0
 d={'p':1/32,'b':1/8,'d':1/4}[f]
 direction=np.clip(v*d,-.5,.5)
 x=y[:,None,:]-direction[:,None,:]*ACTIONS[None,:,0,None]
 co=np.cos(ACTIONS[:,1]*np.pi/8);si=np.sin(ACTIONS[:,1]*np.pi/8)
 x[:,:,1],x[:,:,2]=co*x[:,:,1]+si*x[:,:,2],co*x[:,:,2]-si*x[:,:,1]
 x=np.abs(x)
 n=np.arange(N);cost=np.empty((3,N,len(ACTIONS),2,4))
 for j in range(3):
    u=x[:,:,j]
    for s in (0,1):
        C=cost[j,:,:,s,:]
        C[:,:,0]=u**2;C[:,:,1]=(u-bank[:,2-s,None]-.25*ACTIONS[:,2])**2
        for parity in (0,1):
            best=np.full_like(u,1.e40)
            for m in range(2+parity,1024,2):
                r=bank[:,2*m-s,None]-u
                best=np.minimum(best,r*r+2*((m-1).bit_length()-1)+1)
                if (r>=0).all()or np.all((r>=0)|(bank[:,2*m-s,None]==bank[:,2046,None])):break
            C[:,:,2+parity]=best
 return cost
def price(a,cost,probs):
 # Bellman from j=0 (last value visited) back to j=2
 N=len(a);V=np.zeros((N,len(ACTIONS),4))
 for j in range(3):
    u,v=probs[:,j,0],probs[:,j,1]
    l0=-np.log2(1-u);l1=1-np.log2(u*(1-v));l2=1-np.log2(u*v)
    Q=np.empty_like(V)
    for s in range(4):
        A=cost[j,:,:,s%2,:]
        even=np.minimum(A[:,:,0]+l0[:,None],A[:,:,2]+l2[:,None])+V[:,:,tx(s,0)]
        odd=np.minimum(A[:,:,1]+l1[:,None],A[:,:,3]+l2[:,None])+V[:,:,tx(s,1)]
        Q[:,:,s]=np.minimum(even,odd)
    V=Q
 return V[np.arange(N),:,a['st'].astype(int)]
def labelprice(a,probs):
 R=np.zeros(len(a))
 for j in range(3):
    y=np.abs(a['q'+str(j)])
    p,q=probs[:,j,0],probs[:,j,1]
    R-=np.log2(np.where(y==0,1-p,np.where(y==1,p*(1-q),p*q)))
 return R
def lookup_policy(ta,tb,la,lb,factor):
 idx=masks[factor];codes=np.zeros(1+max(max(la),max(lb)),int);fitting=0.
 for c in np.unique(la):
    u=ta[la==c].sum(0)[idx];codes[c]=idx[u.argmin()]
    fitting+=u[0]-u.min()
 return tb[np.arange(len(lb)),codes[lb]],codes,fitting
def run(k,training,tag,templates=['contrast']):
 a=np.concatenate([subset(q)for q in training]);b=subset(k)
 ta=alternate(a);tb=alternate(b);N=len(b);s=100/lbl(k)['bits']
 # Offsets estimated on training symbols only
 pa=rates(a,a);pb=rates(a,b)
 fields=[];policy=[];signals=[];diag=[];interact=[]
 for template in templates:
    ca=prepare_cost(a,template);cb=prepare_cost(b,template)
    basea=price(a,ca,pa['none']);baseb=price(b,cb,pb['none'])
    base_lbl=labelprice(b,pb['none'])
    for f in factors:
        arm=masks[f]
        n0=basea.sum(0)[arm].argmin();ib=arm[n0];bg=baseb[:,ib]
        for z in single:
            if template!='contrast'and (f not in ['P','PTQ']or z not in ['prior','extent','density','wire','dq','mass','axis']):continue
            if 'E'in f:
                ta0=price(a,ca,pa[z]);tb0=price(b,cb,pb[z])
            else:ta0=basea;tb0=baseb
            zz,w,fit=lookup_policy(ta0,tb0,ta[z],tb[z],f)
            tmp=dict(**lbl(k),training=tag,template=template,role=f,representation=z,n=N,baseline=int(ib),n_changed=int(np.sum(w[tb[z]]!=ib)),
                homogeneous=s*(baseb[:,0]-bg).sum(),value=s*(bg-zz).sum(),total=s*(baseb[:,0]-zz).sum(),
                same_data=s*sum((bg[tb[z]==c].sum()-tb0[tb[z]==c].sum(0)[arm].min())for c in np.unique(tb[z])),
                free=s*(bg-tb0[:,arm].min(1)).sum(),observed_log=s*(base_lbl-labelprice(b,pb[z])).sum())
            fields.append(tmp)
            if template=='contrast' and z in ['wire','mass','axis','count','extent','Ldir','dq','density','prior','total']:
                signals.append(dict(**lbl(k),training=tag,task=f,group=z,baseline=' '.join(map(str,ACTIONS[ib])),actions=' | '.join(','.join(map(str,ACTIONS[q]))for q in w)))
                for p in np.unique(b['poc']):
                    take=b['poc']==p
                    diag.append(dict(**lbl(k),training=tag,task=f,group=z,poc=int(p),count=int(take.sum()),contribution=s*(bg[take]-zz[take]).sum()))
    if template=='contrast':
        # lift each readout independently with the other actions held at default, then measure direct interactions
        for z in ['wire','extent','Ldir','prior','density','dq','total']:
            ca0=price(a,ca,pa[z]);cb0=price(b,cb,pb[z])
            P,T,Q=[lookup_policy(basea,baseb,ta[z],tb[z],f)[1][tb[z]]for f in 'PTQ']
            for action in ('','P','T','Q','E','PTQ','PTQE'):
                vec=np.zeros((N,3),int)
                for i,t in enumerate([P,T,Q]):
                    if 'PTQ'[i]in action:vec[:,i]=ACTIONS[t,i]
                idx=np.all(vec[:,None,:]==ACTIONS[None,:,:],axis=2).argmax(1)
                y=(cb0 if 'E'in action else baseb)[np.arange(N),idx]
                interact.append(dict(**lbl(k),training=tag,representation=z,action=action or '0',value=s*(baseb[:,0]-y).sum()))
 return fields,signals,diag,interact
def work(k):
 return run(k,[v for v in lb if v!=k],'opposite'if k!=ra else'LBjoint',['contrast','detail','pair'])
if __name__=='__main__':
 with cf.ProcessPoolExecutor(3)as pool:rows=list(pool.map(work,paths))
 rows.append(run(ra,[lb[0]],'noParty'))
 for j,name in enumerate(['joint','choice','timeline','interaction']):
    write(name+'.csv',[q for z in rows for q in z[j]])
 for t in rows[:3]:
    for z in ['wire','prior','mass','axis','density','extent','dq','dummy']:
        a=[v for v in t[0]if v['representation']==z and v['template']=='contrast']
        print(a[0]['title'][:3],a[0]['frames'],z,' '.join('%+.5f'%v['value']for v in a),round(a[-1]['observed_log'],6))
