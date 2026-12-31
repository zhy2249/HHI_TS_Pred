from common_report import *
from combine import inventory
part=outD/'part6'
def signals():
    data=rows(r/'price11/signal.csv')
    observed={(x['case'],x['frame'],x['rule']):x for x in data}
    assert len(observed)==len(data)==4128
    checked=[]
    for scope,key,n,p in inventory():
        if scope not in ('main','classB','dev32','history'):continue
        stats=rows(r/'active11check'/key/'diagnostic.csv')
        assert len(stats)==6*n,key
        for v in stats:
            x=observed[key,v['frame'],v['rule']]
            assert int(x['raw_after'])==int(v['length']) and v['chosen']==x['chosen']
            assert int(v['length'])==(r/('active11_'+v['rule'])/key/(v['frame']+'.rbsp')).stat().st_size*8
            if v['rule']=='empty':assert v['chosen']=='0'and int(x['raw_after'])-int(x['raw_before'])in [0,8]
            if v['rule']=='checked':assert int(x['raw_after'])<=int(observed[key,v['frame'],'empty']['raw_after'])
            checked.append(dict(**x,regular=v['regular'],bypass=v['bypass']))
    assert len(checked)==len(data)
    save(part/'side/reads.csv',checked)
    pts=rows(r/'price11/points.csv')
    base={(x['case'],x['name']):x for x in rows(r/'bound10/points.csv')}
    for x in pts:
        if x['name']in ('Current','E85-M','s10_pair'):
            assert x['sha256']==base[x['case'],x['name']]['sha256']
    output=[];slim=[];sub=[];pairs=[]
    for sc,labels in [('CE3',['main']),('B3',['classB']),('CE32dev',['history','dev32'])]:
        a={(x['title'],x['name'],int(x['qp'])):dict(x,cohort=x['scope'],scope=sc)for x in pts if x['scope']in labels}
        assert len(a)==sum(x['scope']in labels for x in pts)
        output.extend(a.values())
        for z in ['empty','bias','syntax','width','context','checked']:
            method='active11_'+z
            for ref in ['Current','E85-M','s10_pair']:
                seq=[]
                for title in sorted({u[0]for u in a}):
                    v=curve(a,title,ref,method)
                    seq.append(v)
                    for q in [22,27,32,37]:sub.append(dict(curve(a,title,ref,method,q),replaced=q))
                pairs.extend(seq)
                rows0=[x for x in checked if x['rule']==z and x['scope']in labels]
                avg=dict(scope=sc,reference=ref,method=method,sequences=len(seq),**{b:st.mean(v[b]for v in seq)for b in BD})
                avg.update(samples=len(rows0),active=sum(int(x['chosen'])>0 for x in rows0),signal_bits=sum(int(x['signal'])for x in rows0),
                           raw_saving=sum(int(x['raw_before'])-int(x['raw_after'])for x in rows0),
                           hhi_saving=sum(int(x['bits'])-int(a[t,method,q]['bits'])for (t,m0,q),x in a.items()if m0=='s10_pair'))
                slim.append(avg)
    for key,arr in [('points',output),('curves',pairs),('qp',sub),('means',slim)]:save(part/'side'/('act_'+key+'.csv'),arr)
    print('S11',recheck(part/'side','act'),len(checked),sum(int(v['regular'])+int(v['bypass'])for v in checked))
    print('payload readout',sum(int(v['raw_after'])for v in checked))
def independent():
    q=r/'reportB8'
    print('independent',recheck(q,'ritual'))
    for f in q.glob('ritual_*.csv'):cp(f,part/'B8'/f.name)
    # B8 carries its own reference. Do not combine these rows with the 3 or 32 picture results.
    z=rows(q/'ritual_pieces.csv');a=[]
    for nm in sorted({v['name']for v in z}):
        row=dict(method=nm)
        for k in ('idr_bits','inter_bits','total'):
            now=sum(int(x[k])for x in z if x['name']==nm)
            base=sum(int(x[k])for x in z if x['name']=='Current')
            row[k]=now;row[k+'_pct']=100*(now/base-1)
        row['share_idr']=100*row['idr_bits']/row['total'];a.append(row)
    save(part/'B8/net_bits.csv',a)
if __name__=='__main__':
    for key in sys.argv[1:]:
        if key=='signal':signals()
        if key=='independent':independent()
