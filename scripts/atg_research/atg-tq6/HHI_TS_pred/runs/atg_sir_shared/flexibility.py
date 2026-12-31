from matchedprice import *
def tag(a):
 return np.ascontiguousarray(a['st'],dtype=np.int32)
def best_path(a,C,R,I):
 # Return class of the minimum per row for the selected P/T pair.
 J=np.arange(len(a));K=C[J,I];s2=tag(a)
 M=np.full(len(a),1e40); Z=np.zeros((len(a),3),int)
 for x in range(10):
    B=K[J,2,s2%2,x]+R[:,0,min(2,x)]
    s1=rolled(s2,x)
    for y in range(10):
        V=B+K[J,1,s1%2,y]+R[:,1+x%2,min(2,y)];s0=rolled(s1,y)
        c0=K[J,0,s0%2,:3]+R[:,3+10*x+y,:];h=c0.argmin(1);m=V+c0[J,h]
        keep=m<M;M[keep]=m[keep];Z[keep,:2]=x,y;Z[keep,2]=h[keep]
 return M,Z
def codes(Z,R):
 n=np.arange(len(Z));a,b,c=Z.T
 return R[n,0,np.minimum(a,2)]+R[n,1+a%2,np.minimum(b,2)]+R[n,3+10*a+b,c]
def runflex(k,trainset,tag0,alternative='contrast'):
 a=np.concatenate([subset(t)for t in trainset]);b=subset(k)
 A,B=get(a,b);R=rates2(B)
 pa=alternate(a);pb=alternate(b);mul=100/lbl(k)['bits']
 Y=prepare_cost2(b,alternative)
 idx=np.flatnonzero(ACTIONS[:,2]==0);P,T=ACTIONS[idx,:2].T
 old=price2(b,Y,R)[:,idx]
 J=np.arange(len(b));result=[];detail=[];fixed=[]
 im=[]
 for charge in [0,4]:
    fees=charge*((P!=0)|(T!=0)).astype(int)
    V=old+fees;act=V.argmin(1)
    D,Z=best_path(b,Y,R,idx[act]);assert np.max(abs(D-old[J,act]))<1e-6
    im.append((fees,V,act,Z))
 refclass=convert(ranks(b));refclass[:,2]=np.minimum(refclass[:,2],2)
 assert np.max(abs(codes(refclass,R)-labelprice2(b,R)))<1e-7
 for key in ['wire','mass','total','count','density','extent','Ldir','prior','previous','dq','axis','shape','dummy','excess','coding','CS']:
    _,F=more(a,b,A,B,pa[key],pb[key]);R2=rates2(F);W=price2(b,Y,R2)[:,idx]
    for fees,V,act,Z in im:
        q0=V[J,act];X=W+fees
        q1=X[J,act];prior=q0-codes(Z,R)+codes(Z,R2)
        opt=X.min(1);i=X.argmin(1)
        qP=np.min(np.where(T[None,:]==T[act,None],X,1.e30),1)
        qT=np.min(np.where(P[None,:]==P[act,None],X,1.e30),1)
        price=q0-prior
        qgain=prior-q1
        pgain=((q1-qP)+(qT-opt))*.5;tgain=((q1-qT)+(qP-opt))*.5
        assert min(qgain.min(),tgain.min(),pgain.min())>=-1.e-7
        assert np.max(abs(price+qgain+pgain+tgain-q0+opt))<1e-7
        charge=int(fees[-1]);cfp=(P[act]!=P[i]);cft=(T[act]!=T[i])
        labelset=dict(**lbl(k),fit=tag0,template=alternative,source=key,tariff=charge)
        incomes=dict(E=price,Q=qgain,P=pgain,T=tgain,search=prior-opt,total=q0-opt,interaction=qP+qT-q1-opt)
        row=dict(**labelset,n=len(b),first=int((act!=0).sum()),last=int((i!=0).sum()),p_switch=cfp.sum(),t_switch=cft.sum(),**{t:mul*v.sum()for t,v in incomes.items()})
        result.append(row)
        if key in ('wire','mass','total','density','prior')and alternative=='contrast':
            for p in sorted(set(b['poc'])):
                sel=b['poc']==p;detail.append(dict(**labelset,poc=int(p),n=sel.sum(),**{t:mul*v[sel].sum()for t,v in incomes.items()}))
        if key in ('wire','mass')and alternative=='contrast':
            Y1,Z1=best_path(b,Y,R2,idx[i]);assert np.max(abs(Y1-W[J,i]))<1.e-6
            _,ZQ=best_path(b,Y,R2,idx[act])
            row.update(n_q=int(np.any(Z!=ZQ,1).sum()))
            for t in range(len(b)):
                fixed.append(dict(**labelset,tu=int(b['num'][t]),poc=int(b['poc'][t]),base=act[t],nova=i[t],label_change=int(np.any(Z[t]!=ZQ[t])),before=q0[t],bill=prior[t],after_q=q1[t],after_pq=qP[t],after_tq=qT[t],after=opt[t]))
        else:row.update(n_q='')
 return result,detail,fixed
jobs=[(k,[j for j in lb if j!=k],'outside'if k in lb else'LBjoint')for k in paths]+[(ra,[lb[0]],'noParty')]
def job(p):return runflex(*p)
if __name__=='__main__':
 with cf.ProcessPoolExecutor(2)as pool:
    r=list(pool.map(job,[(*p,t)for t in ['contrast','detail','pair']for p in jobs]))
 for i,name in enumerate(['pricing','pricing_frames','choice_bills']):
    write(name+'.csv',[x for a in r for x in a[i]])
 for z in r[:4]:
    for q in z[0]:
        if q['source']in ['wire','mass']and q['tariff']==0 or q['source']=='wire':
            print(q['title'][:3],q['fit'],q['source'],q['tariff'],q['p_switch'],q['t_switch'],q['n_q'],*(round(q[t],6)for t in ['E','Q','P','T','search','total']))
