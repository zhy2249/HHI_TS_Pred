from common103 import *
import numpy as np
from scipy.optimize import linprog
import math
from decimal import Decimal,ROUND_FLOOR

from collections import defaultdict
from allocation import library
from collections import defaultdict
def solve(folder):
    scale=16;charge=5
    base=R/'Allocation'
    src={x['case']:x for x in rows(R/'cases.csv')if x['scope'] in FITTING+DEV}
    opts=defaultdict(lambda:np.zeros(7))
    for m,name in enumerate(library):
        for x in rows(base/f'l{m}.csv'):
            c=src[x['case']]
            g,n,h,s,v,a,t=[int(x[k])for k in ['g','n','h','span','visits','hits','tables']]
            z=opts[g,m,n,h,s];cost=float(x['loss'])/int(c['bits'])
            dev=c['scope']in DEV
            if dev:z[1]+=cost/8
            else:
                z[0]+=cost/21;z[2]+=v;z[3]+=a;z[4]+=t;z[5]+=(t+charge*a)*(2 if c['qp']=='22'else 1)
                z[6]+=v*(2 if c['qp']=='22'else 1)
    normal=sum(next(o[2]for k,o in opts.items()if k[0]==g)for g in range(20))
    total=sum(next(o[6]for k,o in opts.items()if k[0]==g)for g in range(20))
    assert int(normal)==10465044

    unit=10**12
    all0=[]
    for g in range(20):
        all0.append(dict(group=g,method='off',model=-1,full=0,short=0,span=0,price=0,work=0))
        for (gi,m,n,h,s),v in opts.items():
            if g!=gi:continue
            # Round downward after converting the exact binary64 price to decimal.
            p=int((Decimal.from_float(float(v[0]*.55+v[1]*.45))*unit).to_integral_value(rounding=ROUND_FLOOR))
            all0.append(dict(group=g,method=library[m],model=m,full=n,short=h,span=s,price=p,work=int(v[5])))
    den=int(total);dump(folder/'tariffs.csv',all0)
    chosen=rows(R/'Selective/policies.csv');out=[]
    for s in rows(R/'Selective/estimates.csv'):
        label=s['name'];ncap=int(label[1:4]);cap=int(s['limit'])
        names={'c':{9,11,12,13},'a':set(range(len(library))),'q':{8,9,10,11,12,13}}
        universe=[x for x in all0 if x['model'] in names[label[0]] or x['model']==-1]
        A=np.zeros((len(universe),22));u=[]
        for i,y in enumerate(universe):
            A[i,y['group']]=1;A[i,20]=-y['full'];A[i,21]=-y['work']/den;u.append(y['price']/1.e6)
        val=linprog([-1]*20+[ncap,cap],A_ub=A,b_ub=u,bounds=[(None,None)]*20+[(0,None)]*2,method='highs',options={'threads':1})
        assert val.success
        cost0,cost1=[int(round(x*1.e6))for x in val.x[-2:]]
        assert min(cost0,cost1)>=0
        # Irrespective of numerical optimizer status this integer is a valid lower bound.
        bound=sum(min((p['price']+cost0*p['full'])*den+cost1*p['work']for p in universe if p['group']==g)for g in range(20))-den*(cost0*ncap+cost1*cap)
        picked=[x for x in chosen if x['name']==label]
        assert len(picked)==20
        def lookup(x):
            return next(y for y in universe if y['method']==x['model'] and all(int(x[t])==y[t] for t in ('group','full','short','span')))
        active=[lookup(x)for x in picked]
        assert sum(x['work']for x in active)<=den*cap and sum(x['full']for x in active)<=ncap
        achieved=sum(x['price']for x in active)+20
        assert achieved*den>=bound
        gap=(achieved*den-bound)*100/(den*unit)
        out.append(dict(name=label,capacity=ncap,budget=cap,work_den=den,scale=unit,lambda_integer=cost0,rho_integer=cost1,low_num=bound,up_num=achieved*den,gap_proxy_pp=gap,used=sum(x['work']for x in active)/den))
        print(label,round(gap,7))
    dump(folder/'certificate.csv',out);sync()
if __name__=='__main__':solve(R/'maths')
