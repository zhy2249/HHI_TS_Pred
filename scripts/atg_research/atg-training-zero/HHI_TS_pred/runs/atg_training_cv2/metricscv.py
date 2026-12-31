from replaycv import *
import itertools
ledger=codec.ledger
terms=ledger.BD
weights={k:'6:1:1'if k=='bd_611_pct'else k[3]for k in terms}
def compare(rr,base='anchor',trial='test',mode='bd'):
 cells=[]
 for row in rr:
    z=row.copy()
    z.update(anchor_rate_kbps=row[base+'_rate_kbps'],test_rate_kbps=row[trial+'_rate_kbps'])
    cells.append(z)
 p=ledger.sequence_result(cells)
 assert p['status']=='complete'and p['measured_points']==4 and p['imputed_points']==p['missing_points']==0,p
 return p if mode=='bd' else [dict(ledger.qp_result(cells,q))for q in old.qps]
def price(b,a,n):
 return b*a['fps']/(1000*n)
def sample(k,g,mode):
 z=data[k];owner=z['fold']
 a=load(F/f'anchors/{k}/done.json')
 def read(kind):
    d=F/f'streams/{kind}/{g}/{k}';p=load(d/'ok.json')
    assert p['stream']==sha(d/'stream.bin')and p['anchor_sha']==a['stream']and p['recon']==a['rec']and p['verified']==a['md5']==z['n']
    assert p['member']==owner and p['case']==k and p['group']==g and p['anchor_bits']==a['bits']
    assert p['fit']==('M1' if kind=='M1'else opposite[owner]if kind=='held'else owner)
    return p
 x=read(mode)
 b=dict(case=k,group=g,method=mode,fit=x['fit'],member=owner,config=z['cfg'],category=z['cl'],sequence=z['title'],start=z['start'],frames=z['n'],qp=z['q'],ip=z['ip'],status='measured',anchor_record_status='pass',test_record_status='pass',anchor_bits=a['bits'],test_bits=x['bits'],test_bytes=x['bytes'],header_bits=x['header_bits'],id_bits=x['id_cost'],anchor_rate_kbps=price(a['bits'],a,z['n']),test_rate_kbps=price(x['bits'],a,z['n']),delta_rate_pct=100*(x['bits']/a['bits']-1),equal_id_rate_kbps=price(x['bits']-x['id_cost'],a,z['n']),anchor=a['stream'],stream=x['stream'],model=x['tag'],recon=x['recon'],hashes=x['verified'])
 for c in 'yuv':b['anchor_psnr_'+c+'_db']=b['test_psnr_'+c+'_db']=a[c]
 return b
def avg(r,key):return st.mean(z[key]for z in r)
def result(g,d,seq,mode):
 u=[sample(k,g,mode) for k,z in data.items()if z['cfg']==d and z['title']==seq];assert len(u)==4
 head=dict(group=g,method=mode,fit=u[0]['fit'],member=u[0]['member'],config=d,category=category[seq],sequence=seq)
 assert all(o['fit']==head['fit']for o in u)
 c=dict(**head,**compare(u))
 c['equal_id_pct']=compare(u,trial='equal_id')['bd_611_pct']
 qp=[dict(**head,**row)for row in compare(u,mode='qp')]
 assert all(x['status']=='calculated'for x in qp)
 return u,c,qp
def details(g,d,seq):
 allm={m:result(g,d,seq,m)for m in ('held','inside','M1')}
 rows=[];points=[];diag=[]
 for m,(p,c,q) in allm.items():
    rows.append(c);diag.extend(q);points.extend(p)
    for x in p:
        for name,(other,_,_) in allm.items():x[name+'_rate_kbps']=next(v['test_rate_kbps']for v in other if v['case']==x['case'])
    c['direct_m1_pct']=compare(p,'M1')['bd_611_pct']
    c['direct_inside_pct']=compare(p,'inside')['bd_611_pct']
    c['recovery_pct']=100*c['bd_611_pct']/allm['M1'][1]['bd_611_pct']
 return points,rows,diag
def summarize(rows,g,d,selection):
 r=[z for z in rows if z['config']==d and z['group']==g and (selection=='union'or (z['member']==selection if selection in groups else z['category']==selection))]
 h=[x for x in r if x['method']=='held']
 o=[x for x in r if x['method']=='M1']
 t=[x for x in r if x['method']=='inside']
 assert len(h)==len(t)==len(o)==len(set(q['sequence']for q in h))and len(h)
 out=dict(group=g,algorithm=tags[g],config=d,slice=selection,n_titles=len(h),n_qp_points=len(h)*4)
 for prefix,v in [('held',h),('M1',o),('inside',t)]:
    for k in terms:out[prefix+'_'+k]=avg(v,k)
 out.update(recovery_pct=100*avg(h,'bd_611_pct')/avg(o,'bd_611_pct'),direct_vs_M1_pct=avg(h,'direct_m1_pct'),direct_vs_inside_pct=avg(h,'direct_inside_pct'),inside_gap_pp=avg(h,'bd_611_pct')-avg(t,'bd_611_pct'),equal_id_pct=avg(h,'equal_id_pct'),equal_id_recovery_pct=100*avg(h,'equal_id_pct')/avg(o,'bd_611_pct'))
 return out
def compute():
 assert audit()
 ledger.self_test()
 rows=[];qp=[];points=[];sums=[]
 for cfg in ('LB','RA'):
    names=sorted({v['title']for v in data.values()if v['cfg']==cfg})
    for g in tags:
        for seq in names:
            p,c,q=details(g,cfg,seq)
            rows+=c;qp+=q;points+=p
        for subset in ('I','II','C','E','union'):
            out=summarize(rows,g,cfg,subset);sums.append(out)
        a0,a1,_,_,ax=sums[-5:]
        for k in terms:
            key='held_'+k
            assert abs((a0['n_titles']*a0[key]+a1['n_titles']*a1[key])/ax['n_titles']-ax[key])<1e-11
        print(cfg,g,*['%+.5f'%ax[x]for x in ('held_bd_611_pct','M1_bd_611_pct','inside_bd_611_pct','recovery_pct','direct_vs_M1_pct','direct_vs_inside_pct')])
 ptr=[t for t in points if t['method']=='held']
 assert len(points)==len(qp)==432 and len(rows)==108 and len(ptr)==len(set((t['case'],t['group'])for t in ptr))==144
 assert sum(t['hashes']for t in ptr)==4668
 check=csvread('checks.csv')
 assert len(check)==432
 for title,items in (('points',points),('curves',rows),('qp',qp),('summary',sums),('held_points',ptr),('union',[x for x in rows if x['method']=='held'])):write(F/(title+'.csv'),items)
if __name__=='__main__':compute()
