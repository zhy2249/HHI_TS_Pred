from recode import *
def delta(q,den):return 100*(q/den-1)
def row(obj,variant='actual'):
    z=stored[obj['case']];i=obj['group'];k=obj['case']
    a=load(X/'verify/ref'/k/'complete.json');b=load(X/'verify'/f'prod{i}'/k/'complete.json')
    assert a['rec']==b['rec']==obj['recon'] and obj['verified']==z['n']
    assert a['bits']==obj['current'] and pps(obj['case'])>=1
    assert obj['sha']==sha(R/'streams'/obj['method']/k/'v.bin')
    baseline=obj['method'].startswith('seed')
    short_id=obj['bits']-(0 if baseline else obj['header']-3*8*pps(k))
    t=dict(case=k,group=i,arm=obj['method'].split('-')[0],cfg=z['cfg'],sequence=z['title'],qp=z['q'],frames=z['n'],start=z['start'],ip=z['ip'],status='measured',anchor_record_status='pass',test_record_status='pass',anchor_bits=a['bits'],seed_bits=b['bits'],test_bits=obj['bits'],fixed_header=short_id,total_bytes=obj['bytes'],header_delta=obj['header'],extra_signal_bits=obj['bits']-short_id,anchor_rate_kbps=obj['anchor'],test_rate_kbps=obj['rate'],rate_delta=delta(obj['bits'],a['bits']),vs_seed=delta(obj['bits'],b['bits']),raw_payload=obj['raw_payload'],sha=obj['sha'],rec=obj['recon'],md5=obj['verified'])
    for c in 'yuv':t['anchor_psnr_'+c+'_db']=t['test_psnr_'+c+'_db']=obj[c]
    return t
def pps(k):
 return sum(old.typ(u)==17 for _,u in old.nal(stored[k]['file'].read_bytes()))
def curve(data,kind):
 z=[]
 for i in data:
    c=i.copy()
    if kind=='fixed':c['test_rate_kbps']*=i['fixed_header']/i['test_bits']
    elif kind=='direct':c['anchor_rate_kbps']*=i['seed_bits']/i['anchor_bits']
    z.append(c)
 m=ledger.sequence_result(z);assert m['status']=='complete',m
 return m
def runbd(final=False):
 ledger.self_test()
 records=[];qdata=[];curves=[];sums=[]
 for i in [1,2,3]:
    for part in ['seed','A','B','AB','Z']:
        name=f'{part}-{i}'
        d=R/'streams'/name
        if not final and len(list(d.glob('*/pass.json')))!=16:continue
        seqs=[]
        for cfg in ('LB','RA'):
            for title in ('BQMall','Johnny'):
                p=[row(load(d/k/'pass.json')) for k in cases if stored[k]['title']==title and stored[k]['cfg']==cfg]
                assert len(p)==4
                records.extend(p)
                key=dict(group=i,arm=part,cfg=cfg,sequence=title)
                m=dict(**key,**curve(p,'actual'))
                m['vs_m1_pct']=curve(p,'direct')['bd_611_pct']
                m['equal_id_pct']=curve(p,'fixed')['bd_611_pct']
                if part=='seed':den=m['bd_611_pct']
                else:den=next(r['bd_611_pct']for r in curves if r['group']==i and r['arm']=='seed'and r['sequence']==title and r['cfg']==cfg)
                m['original_pct']=den;m['recovery']=100*m['bd_611_pct']/den
                assert den<0
                curves.append(m);seqs.append(m)
                for qp in old.qps:
                    z=ledger.qp_result(p,qp);assert z['status']=='calculated'
                    qdata.append(dict(**key,**z))
        for cfg in ('LB','RA','both'):
            a=[r for r in seqs if cfg=='both'or r['cfg']==cfg]
            t={q:st.mean(r[q]for r in a)for q in (*ledger.BD,'vs_m1_pct','original_pct','equal_id_pct')}
            rec=100*t['bd_611_pct']/t['original_pct']
            sums.append(dict(group=i,arm=part,cfg=cfg,n=len(a),**t,recovery=rec,fixed_recovery=100*t['equal_id_pct']/t['original_pct'],worst_title=min(r['recovery']for r in a)))
        print(i,part,' '.join('%+.4f (%.2f%%)'%(q['bd_611_pct'],q['recovery'])for q in sums[-3:]),'ID eq %.2f%%'%sums[-1]['fixed_recovery'])
 if final:
    assert len(records)==240 and len(curves)==60 and len(qdata)==240 and sum(t['md5']for t in records)==7800
    for name,t in [('points',records),('curves',curves),('qp',qdata),('summary',sums)]:write(R/(name+'.csv'),t)
if __name__=='__main__':runbd('final'in sys.argv)
