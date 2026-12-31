from dev import *
import ts_results_ledger as ledger
f=R/'verify'
for cfg in ['LB','RA']:
 for who in ['old1','prod1','old2','prod2','old3','prod3']:
    values=[]
    for title in ['BQMall','Johnny']:
        table=[]
        for k,z in cases.items():
            if z['cfg']!=cfg or z['title']!=title or z['role']!='test' or not(f/who/k/'complete.json').is_file():continue
            a=load(f/'ref'/k/'complete.json');b=load(f/who/k/'complete.json')
            pt=dict(qp=z['q'],status='measured',anchor_record_status='pass',test_record_status='pass')
            for tag,t in [('anchor',a),('test',b)]:
                pt[tag+'_rate_kbps']=t['bits']*t['prices']['fps']/(1000*z['n'])
                for c in 'yuv':pt[tag+'_psnr_'+c+'_db']=t['prices'][c]
            table.append(pt)
        if len(table)==4:values.append(ledger.sequence_result(table)['bd_611_pct'])
    if values:print(cfg,who,'[',*(round(v,4)for v in values),']','mean',round(st.mean(values),4)if len(values)==2 else'-')
