from report11 import *
def source_time(label):
    f=R/'timing'/('confirmed'if label=='increment'else label);dst=M/'time'/label
    pp=rows(out/'points.csv');idx={(x['case'],x['name']):x for x in pp}
    if label=='scale':idx.update({(x['case'],'H1'):x for x in rows(R/'Phys/ce/points.csv')if x['name']=='physical'})
    points=rows(f/'clock.csv');overall=rows(f/'totals.csv')
    tags=[x['tag']for x in overall];assert tags[0]=='Current'
    keys=sorted({x['case']for x in points})
    assert len(keys)==(4 if label in ('pilot','scale')else 28)
    assert len(points)==2*len(tags)*len(keys)
    inv={}
    for p in points:
        key=p['case'];name=p['method'];cycle=int(p['cycle']);row=idx[key,name if name!='T1_0'else'Current']
        assert p['input']==row['sha256'] and p['frames']==p['md5']=='32' and p['core']=='4' and float(p['cpu'])>0
        h=R2 if name=='W1'else R4 if name in ('M4','K2')else R
        tag=name if name!='T1_0'else'T1'
        assert p['decoder']==(identity['reference']['DecoderApp']if name=='Current'else json.loads((h/'versions'/tag/'identity.json').read_text())['apps']['DecoderApp'])
        assert (key,name,cycle)not in inv
        inv[key,name,cycle]=p
    exact=[];groups=[]
    for v in overall:
        mth=v['tag'];data=[]
        for key in keys:
            xx=[inv[key,mth,i] for i in [0,1]]
            assert int(xx[0]['slot'])+int(xx[1]['slot'])==len(tags)-1
            a,b=map(lambda x:float(x['cpu']),xx);u,w=(float(inv[key,'Current',i]['cpu'])for i in (0,1))
            data.append(dict(batch=label,method=mth,**subset(idx[key,'Current'],'case title category qp start frames'),cpu0=a,cpu1=b,reference0=u,reference1=w,ratio0=100*a/u,ratio1=100*b/w,rel=100*(a+b)/(u+w),movement=abs(100*a/u-100*b/w)))
        exact+=data
        sets={'overall':data}
        for name in ['title','category','qp']:
            for val in sorted(set(x[name]for x in data)):sets[val]=[x for x in data if x[name]==val]
        for key,z in sets.items():
            a,b,u,w=[sum(x[t]for x in z)for t in ['cpu0','cpu1','reference0','reference1']]
            worst=max(z,key=lambda x:x['rel'])
            q=dict(batch=label,method=mth,subset=key,n=len(z),cpu=a+b,reference=u+w,rel=100*(a+b)/(u+w),first=100*a/u,second=100*b/w,equal=stat.mean(x['rel']for x in z),median=stat.median(x['rel']for x in z),under108=sum(x['rel']<=108 for x in z),worst=worst['case'],peak=worst['rel'],swing=max(x['movement']for x in z))
            groups.append(q)
            if key=='overall':assert abs(q['rel']-float(v['rel']))<1e-8
    for p in ['clock','totals']:pick(f/(p+'.csv'),dst/(p+'.csv'))
    dump(dst/'per_point.csv',exact);dump(dst/'groups.csv',groups)
    return [q for q in groups if q['subset']=='overall']
def times(summary):
    return table(['方法','CPU 秒','总比 %','首轮','反序','逐点等权','≤108%','最差 %'],[[v['method'],n(v['cpu'],3),n(v['rel'],2),n(v['first'],2),n(v['second'],2),n(v['equal'],2),f"{v['under108']}/{v['n']}",n(v['peak'],2)]for v in summary])
def compare():
    for k in ['main','pilot','next']:print(k,[(x['method'],round(x['rel'],3))for x in source_time(k)])
    sync()
if __name__=='__main__':compare()


