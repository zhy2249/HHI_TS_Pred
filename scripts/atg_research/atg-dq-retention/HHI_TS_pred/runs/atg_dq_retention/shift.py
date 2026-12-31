from hold import *
from assess import *
from collections import defaultdict
routes=['transfer_plus','transfer_minus','new_plus','new_minus','observed_only']
def extras(k,finish=True):
 d=R/'control2'/k
 if finish:
    assert sha(d/'twins.csv')==jsonfile(d/'receipt.json')['twins']
    assert sha(d/'paths.csv')==sha(R/'validation'/k/'paths.csv')
 f=(d/'twins.csv').open();out=[];infos=[];fees=[]
 rows=defaultdict(list)
 for v,a in visits(k,'control2',finish):
    i=int(v['id']);j=int(v['visit']);lam=float(v['lambda'])
    o=a[a[:,2]<=3]
    table=list(itertools.islice(f,len(o)))
    if not finish and (len(table)!=len(o)or not table[-1].endswith('\n')):break
    e=np.loadtxt(table,delimiter=',',dtype=np.int64,ndmin=2)
    assert np.all(e[:,0]==j)
    price=o[:,24]/32768
    D=np.column_stack((o[:,23],e[:,3:8]))
    C=price[:,None]+D/lam
    g=C.min(0);seq=np.where(o[:,2]==3)[0];seq=seq[np.argsort(o[seq,12],kind='stable')]
    B=np.r_[np.flatnonzero(o[:,2]<3),seq[:8]]
    b=C[B].min(0)
    reg=(C[o[:,2]<=1]).min(0)
    J=a[:,24]/32768+a[:,23]/lam
    pre=J[a[:,2]<=5].min()
    fixed=C[0,0]-C[0];full=g[0]-g
    H=J[a[:,2]!=6].min()-J.min()
    assert abs(H-(pre-J.min()))<1.e-7
    for p,n in enumerate(routes,1):
       r0=C[:,0].argmin();r1=C[:,p].argmin()
       dR=price[r1]-price[r0];dD=D[r1,p]-D[r0,0]
       assert abs(float(dR+dD/lam)+full[p])<1.e-6
       if e[0,1]+e[0,2]==0 and p>=1:assert fixed[p]==0
       w=dict(id=i,poc=int(v['poc']),rule=n,h0=int(e[0,1]),h1=int(e[0,2]),exposed=int(e[0,1]+e[0,2]>0),
         fixed=fixed[p],terminal=reg[0]-reg[p],top8=b[0]-b[p],full=full[p],reselect=C[r0,p]-g[p],
         dR=dR,dD=dD,dDeq=dD/lam,changed=int(r0!=r1),two=H,ndouble=sum(a[:,2]==6),
         paid=full[p].clip(0.)-1,low=full[p],high=full[p])
       rows[i,n].append(w)
 if finish:assert f.readline()==''
 f.close()
 for (i,n),vs in rows.items():
    vs=list({tuple(q.values()):q for q in vs}.values())
    x=vs[0].copy()
    for t in list(x)[6:]:x[t]=stat.mean(float(v[t])for v in vs)
    x['low']=min(float(v['full'])for v in vs);x['high']=max(float(v['full'])for v in vs)
    out.append(x)
 if finish:save(d/'bridge.csv',out)
 for n in routes:
    g=[t for t in out if t['rule']==n]
    if not g:continue
    b=int(cat[k]['bits'])
    vals={t:sum(q[t]for q in g)for t in list(g[0])[3:]}
    s=dict(case=k,rule=n,n=len(g),bits=b,**vals,netPct=100*vals['full']/b)
    fees.append(s);print(k,n,len(g),*[round(s[t],4)for t in ['fixed','top8','full','netPct','two']])
 return fees
if __name__=='__main__':
 fin='final'in sys.argv
 a=sum([extras(k,fin)for k in hold],[])
 if fin:save(R/'shift.csv',a)
