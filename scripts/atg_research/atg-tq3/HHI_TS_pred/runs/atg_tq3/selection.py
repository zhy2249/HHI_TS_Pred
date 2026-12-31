from probe import *
from shadow import patchR
def make():
 s=(R/'sample.h').read_text()
 s=s.replace('#include "basis_table.h"','#include "CostShadow.h"').replace('!TU::getDelayedSignCoding','intra||!TU::getDelayedSignCoding')
 s=s[:s.index(' // DCT of the Laplacian')]+s[s.index(' auto measure='):]
 s=s.replace('d0,p1,m1,p2,m2,p3,m3','d0,dR2').replace('m<7','m<2').replace('add=delta[m];','checkR::rule=4;').replace('add=nullptr;','checkR::rule=0;')
 s=s[:s.index(' for(int m=0;m<2',s.index('restore();measure(s0'))]+''' restore();solve(tu,CCoeffBuf(src,b),qp,lambda,ctx);
 for(int t=0;t<4;t++){
    auto&l=leaf[t];if(l.last<0)continue;
    restore();std::copy_n(l.q,n,q);tu.lastPos[c]=l.last;measure(t,1);
 }
 restore();entries.erase(it);
}
}
'''
 (R/'search.h').write_text(s)
 relink(build,S,'Search','Decoder',[('DecCu','Decoder'),('CABACReader','Decoder'),('TrQuant','Common'),('DepQuant','Common')],lambda n,s:patchR(n,s)if n=='TrQuant'else patch(n,s).replace('sample.h','search.h'))
def test(k):
 d=R/'search'/k;d.mkdir(exist_ok=True,parents=True)
 (d/'lam.txt').write_bytes((R/'paths'/k/'lam.txt').read_bytes())
 u=run(k,R/'Search',d,source(k));u['price']=sha(d/'lam.txt');u['entries']=sha(d/'costs.csv')
 (d/'check.json').write_text(json.dumps(u,indent=1))
 v=np.loadtxt(d/'costs.csv',delimiter=',',skiprows=1)
 tab=np.loadtxt(R/'cross'/k/'dual.csv',delimiter=',',dtype=int)
 base=v[v[:,11]==0]
 assert len(base)==len(tab)and np.array_equal(base[:,1:7],tab[:,:6]) and np.array_equal(base[:,16:18],tab[:,6:8])
 rows=[]
 for j in range(1,len(base)+1):
    b=v[v[:,0]==j]
    A=b[:,14]+b[:,16]/b[:,15]
    N=b[:,14]+b[:,17]/b[:,15]
    i=A.argmin();r=N.argmin()
    g=A[i]-N[r];fixed=A[0]-N[0];same=A[i]-N[i];extra=N[i]-N[r]
    assert abs(g-same-extra)<1.e-7
    rows.append(dict(id=j,choiceOld=i,choiceNew=r,baseToOld=A[0]-A[i],baseToNew=A[0]-N[r],fixed=fixed,same=same,rank=extra,reprGain=g,
        dD=b[r,17]-b[i,16],dR=b[r,14]-b[i,14],dDeq=(b[r,17]-b[i,16])/b[i,15],regretOld=A[r]-A[i],paths=len(b),distinct=int(i!=r)))
 save(d/'local.csv',rows)
 out=dict(case=k,N=len(rows),bits=int(cat[k]['bits']),**{key:sum(a[key]for a in rows)for key in rows[0]if key not in ('id','choiceOld','choiceNew')})
 print(k,out,flush=True);return out
if __name__=='__main__':
 if 'build'in sys.argv:make()
 save(R/'rerank.csv',[test(k)for k in keys])
