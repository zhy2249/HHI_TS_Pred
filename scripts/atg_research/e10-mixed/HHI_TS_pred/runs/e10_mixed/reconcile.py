from dev import *
import ts_results_ledger as ledger
def calc():
 ext=rows('external/points.csv')
 d={ (x['key'],int(x['group'])):x for x in ext}
 by={}
 for k,i in d:
    if i!=1:continue
    a=d[k,2];b=d[k,3];g=(a['config'],a['sequence'],a['cl'])
    t=dict(qp=int(a['qp']),anchor_record_status=a['test_record_status'],test_record_status=b['test_record_status'],status='measured')
    for name,item in [('anchor',a),('test',b)]:
        for z in ledger.METRICS:t[name+'_'+z]=float(item['test_'+z])
    by.setdefault(g,[]).append(t)
 curves=[]
 for (cfg,title,cl),data in sorted(by.items()):
    t=ledger.sequence_result(data);assert t['status']=='complete'
    curves.append(dict(config=cfg,title=title,cl=cl,anchor='external_v2',test='external_v3',**t))
 assert len(curves)==15
 for cfg in ['lb','ra']:print(cfg,'external v3 vs v2',st.mean(x['bd_611_pct'] for x in curves if x['config']==cfg))
 save('external/v3_vs_v2.csv',curves)
 z=[]
 for i in (1,3):
    for arm in ('parent','nearest','list','fixed','distance','joint'):
        d=[x for x in rows('dev_points.csv') if x['design']==arm and int(x['group'])==i]
        for cfg in ('LB','RA'):
            a=[float(x['delta_pct'])for x in d if x['config']==cfg]
            z.append(dict(group=i,branch=arm,config=cfg,n=len(a),avg_fixed_pct=st.mean(a),worst_fixed_pct=max(a)))
 save('results/dev_summary.csv',z)
def checkbench():
 capture=rows('results/layout.csv');print('sizes',[x['state_B']for x in capture])
 for name in ['old1','old2','old3','prod1','prod2','prod3']:
    v=next(q for q in capture if q['program']==name)
    assert v['decoder_sha']==sha(R/name/'bin/release/DecoderApp')
if __name__=='__main__':calc();checkbench()
