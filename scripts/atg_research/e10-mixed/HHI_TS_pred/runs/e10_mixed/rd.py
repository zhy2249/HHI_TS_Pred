from verifyset import *
from collections import defaultdict
def loadpoint(k,m):
 v=R/'verify'/m/k/'complete.json'
 if not v.exists():return
 a=load(v)
 assert a['case']==k and a['method']==m and a['md5']==cases[k]['n']
 assert a['stream']==sha(getstream(m,k))and a['codec']==sha(app(m)/'DecoderApp')
 return a
def one(k,an,vs,a,b):
 z=cases[k];assert a['rec']==b['rec'] and a['prices']==b['prices']
 p=a['prices'];n=z['n']
 row=dict(config=z['cfg']+'_HIGH',sequence=z['title'],case=k,qp=z['q'],frames=n,start=z['start'],ip=z['ip'],anchor=an,variant=vs,mode='integer+native-decode',status='measured',anchor_record_status='pass',test_record_status='pass')
 for tag,obj in [('anchor',a),('test',b)]:
    row[tag+'_rate_kbps']=obj['bits']*p['fps']/(1000*n)
    row[tag+'_bits']=obj['bits'];row[tag+'_file_bytes']=obj['bytes'];row[tag+'_sha256']=obj['stream']
    for c in 'yuv':row[tag+'_psnr_'+c+'_db']=p[c]
 row['rate_pct']=100*(b['bits']/a['bits']-1)
 row['reconstruction']=a['rec']
 return row
def savep(name,v):
 if v:save(R/'results'/name,v)
pairs=[('ref',m)for m in ['old1','prod1','old2','prod2','old3','prod3']]+[('old1','prod1'),('old3','prod3'),('old2','prod2'),('prod2','prod3')]
def summarise(final=False):
 ledger.self_test()
 pts=[];curves=[];qp=[];summary=[];ql=[];streams=[];frames=[];catalog=[]
 for k,z in cases.items():
    if z['role']!='test':continue
    v=loadpoint(k,'ref')
    if not v:
        if final:raise ValueError(k)
        continue
    rec=v['rec'];fps=v['prices']['fps']
    catalog.append(dict(case=k,role=z['role'],config=z['cfg'],sequence=z['title'],qp=z['q'],start=z['start'],frames=z['n'],anchor=z['kind'],**v['prices']))
    for m in methods:
        item=loadpoint(k,m)
        if not item:
            if final:raise ValueError((k,m))
            continue
        assert item['rec']==rec
        streams.append({c:v for c,v in item.items()if c!='prices'})
        if m in ['ref','old0','prod0']:continue
        a=rows(R/'verify/ref'/k/'frames.csv')
        changed=load(R/'tapes'/(m+'_Original')/k/'ok.json')['frames']
        assert len(a)==len(changed)==z['n']
        by=defaultdict(lambda:[0,0,0])
        for i,fr in enumerate(a):
            frames.append(dict(case=k,method=m,order=i,**fr,payload_saved=changed[i],vcl_size_delta=-changed[i]))
        hdr=item['bits']-v['bits']+sum(changed)
        assert hdr>=0
        streams[-1].update(vcl_delta=-sum(changed),signal_delta=hdr)
 for x in streams:
    if 'vcl_delta'not in x:x.update(vcl_delta=0,signal_delta=0)
 for cfg in ('LB','RA'):
    for an,vs in pairs:
        group=[]
        for title in ('BQMall','Johnny'):
            chosen=[]
            for k,z in cases.items():
                if z['role']!='test'or z['cfg']!=cfg or z['title']!=title:continue
                a,b=loadpoint(k,an),loadpoint(k,vs)
                if a and b:chosen.append(one(k,an,vs,a,b))
            pts.extend(chosen)
            if len(chosen)<4:continue
            bd=ledger.sequence_result(chosen);assert bd['status']=='complete',bd
            id=dict(config=cfg+'_HIGH',sequence=title,anchor=an,variant=vs)
            group.append(dict(**id,**bd));curves.append(group[-1])
            for q in qps:
                x=ledger.qp_result(chosen,q);assert x['status']=='calculated',x
                qp.append(dict(**id,**x))
        if len(group)!=2:continue
        head=dict(config=cfg+'_HIGH',anchor=an,variant=vs,n=2)
        g=dict(**head,**{s:st.mean(r[s]for r in group)for s in ledger.BD})
        summary.append(g)
        for q in qps:
            x=[r for r in qp if r['config']==cfg+'_HIGH' and r['qp']==q and r['anchor']==an and r['variant']==vs]
            assert len(x)==2
            ql.append(dict(**head,qp=q,**{s:st.mean(r[s]for r in x)for s in ledger.BD}))
        print(cfg,an,vs,' '.join('%+.4f'%x['bd_611_pct']for x in group),'=>',' '.join('%+.5f'%g[s]for s in ledger.BD))
 if final:
    assert (len(pts),len(curves),len(summary),len(streams),len(frames))==(160,40,20,144,3120)
    assert sum(r['md5']for r in streams)==4680
 for n,x in [('catalog',catalog),('streams',streams),('points',pts),('curves',curves),('qp',qp),('summary',summary),('qp_avg',ql),('frames',frames)]:
    savep(n+'.csv',x)
 print('records',len(pts),len(curves),len(summary),len(streams),len(frames))
if __name__=='__main__':summarise('final'in sys.argv)
