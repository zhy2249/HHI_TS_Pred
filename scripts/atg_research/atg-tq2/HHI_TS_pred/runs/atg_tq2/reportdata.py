from common import *
from price_rd import *
import numpy as np
def timing(src,stem):
    a=read(R/src);keys=list(dict.fromkeys(q['case']for q in a))
    methods=list(dict.fromkeys(q['method']for q in a))
    pick=lambda k,v:sorted([q for q in a if q['case']==k and q['method']==v],key=lambda q:int(q['round']))
    t=lambda k,v:[float(q['cpu']) for q in pick(k,v)]
    at=lambda k,v:stat.median(t(k,v))
    total=lambda x:sum(at(k,x) for k in keys)
    r=[]
    for m in methods:
        for k in keys:
            assert len(t(k,m))==len(methods)
            pairs=[100*x/y for x,y in zip(t(k,m),t(k,'original'))]
            r.append(dict(method=m,point=k,cpu_sec=at(k,m),control_sec=at(k,'original'),ratio_pct=100*at(k,m)/at(k,'original'),min_pair=min(pairs),max_pair=max(pairs)))
        pairs=[100*sum(t(k,m)[i] for k in keys)/sum(t(k,'original')[i] for k in keys)for i in range(len(methods))]
        r.append(dict(method=m,point='all',cpu_sec=total(m),control_sec=total('original'),ratio_pct=100*total(m)/total('original'),min_pair=min(pairs),max_pair=max(pairs)))
        print(m,*(round(float(z),4)for z in list(r[-1].values())[2:]))
    save(R/(stem+'.csv'),r)
def budgets():
    rows=[]
    for method,file in [('U32','joint/0_12.tq'),('H8','head/0_12.tq')]:
        from lattice import parse
        D,F,N,a,w=parse(R/file)
        m=sum(int(t[2]) for t in a)
        sizes=[len([t for t in a if i(t[0])])for i in [lambda f:2<=f<72,lambda f:f<2 or 72<=f<88,lambda f:f>=88]]
        index=sum(2+x[-1]-x[3]for x in a)
        B=N*D*2+F*2+2*m+8+513+4*257
        G=N*D+F*2+2*m+8+2*D+513+4*257
        print(method,D,F,N,m,sizes,index,B,G)
        rows.append(dict(method=method,channels=D,fields=F,rows=N,thresholds=m,static=sizes[0],dynamic=sizes[1],detail=sizes[2],expanded_index=index,int16_bytes=B,int8_bytes=G))
    save(R/'table_sizes.csv',rows)
def curves():
    self_test()
    selected={'E32':('CE32','127'),'E32-coeff':('CE32','120'),'E32-res':('CE32','124'),'E32-space':('CE32','3'),
        'U32':('uCE32','U32'),'U32-coeff':('uCE32','U32-spec'),'U32-res':('uCE32','U32-res'),'U32-space':('uCE32','U32-sp'),'U32-basic':('uCE32','U32-basic'),
        'G4':('gCE32','grid4'),'G4-control':('gCE32','plain4'),'G16':('gCE32','grid16'),'G16-control':('gCE32','plain16'),'H8':('hCE32','H8')}
    data=R/'result'
    table={}
    for name,(page,tag) in selected.items():
        for row in read(data/page/'points.csv'):
            if row['name'] not in ('Current',tag):continue
            key=name if tag==row['name'] else 'Current'
            z=dict(row,scope='CE32',name=key)
            k=(z['title'],key,int(z['qp']))
            if k in table:assert z==table[k]
            table[k]=z
    assert len(table)==15*28
    r=[];q=[];means=[]
    for ref,test in [('Current',x)for x in selected]+[('U32','G4'),('U32','H8'),('U32','E32'),('G4-control','G4'),('G16-control','G16'),('U32-basic','U32'),('U32-res','U32'),('U32-space','U32')]:
        tmp=[]
        for title in sorted(set(x[0]for x in table)):
            row=curve(table,title,ref,test);assert row['gap']<1e-8
            tmp.append(dict(row,category=table[title,test,22]['category']))
            for p in (22,27,32,37):q.append(dict(curve(table,title,ref,test,p),replaced=p))
        r+=tmp
        for group in ['C','E','CE']:
            part=[x for x in tmp if group=='CE' or x['category']==group]
            means.append(dict(ref=ref,test=test,group=group,wins=sum(x['bd_611_pct']<0 for x in part),**{b:stat.mean(x[b]for x in part)for b in BD}))
        print(ref,test,*[round(z['bd_611_pct'],5)for z in means[-3:]])
    save(R/'comparison.csv',means);save(R/'detailed.csv',r);save(R/'byqp.csv',q);save(R/'inputs.csv',list(table.values()))
def segments():
    table=[]
    for page,name in [('hCE32','H8'),('uCE32','U32'),('gCE32','grid4'),('CE32','127')]:
        rows=read(R/'result'/page/'fees.csv')
        for k in rows:
            if k['method']!=name:continue
            row=cat[k['case']];p,a=area(k['case']);b=count(prefix((p/'input.bin').read_bytes(),1));allb=int(row['bits'])
            table.append(dict(k,qp=row['qp'],title=row['title'],first_ref=b,rest_ref=allb-b,first_pct=100*float(k['first'])/b,rest_pct=100*float(k['later'])/(allb-b)))
        curr=[x for x in table if x['method']==name]
        print(name,'points',sum(float(x['overall'])<0 for x in curr),'mean %',*[round(stat.mean(float(x[u])for x in curr),4) for u in ['first_pct','rest_pct']],'qp',*[round(stat.mean(float(x['percent'])for x in curr if int(x['qp'])==p),4)for p in [22,27,32,37]])
    save(R/'segments.csv',table)
if __name__=='__main__':
    timing('cpuA.csv','statsA');timing('cpuB.csv','statsB');budgets();curves();segments()
