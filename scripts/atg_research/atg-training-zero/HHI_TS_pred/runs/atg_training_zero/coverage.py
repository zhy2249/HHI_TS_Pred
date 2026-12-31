from bank import *
hdr='group,arm,case,train_hits,seen,total_cells,test_hits,miss,lt16,lt100,tv\n'
for g in (1,2,3):
 out=subprocess.check_output(['./coverage',str(g)],text=True);hdr+=out
synced(R/'coverage.csv',hdr)
data=csvread('coverage.csv')
assert len(data)==144
result=[]
for r in csvread('curves.csv'):
 if r['arm'] not in ('A','B','AB'):continue
 rows=[t for t in data if t['group']==r['group'] and t['arm']==r['arm']and stored[t['case']]['title']==r['sequence'] and stored[t['case']]['cfg']==r['cfg']]
 assert len(rows)==4
 def tot(k):return sum(int(q[k])for q in rows)
 a=dict(group=r['group'],arm=r['arm'],cfg=r['cfg'],sequence=r['sequence'],seen=rows[0]['seen'],tables_x64=rows[0]['total_cells'],miss_hits_pct=100*tot('miss')/tot('test_hits'),under16_hits_pct=100*tot('lt16')/tot('test_hits'),under100_hits_pct=100*tot('lt100')/tot('test_hits'),mean_address_tv=st.mean(float(q['tv'])for q in rows),recovery=r['recovery'])
 result.append(a)
 print(*[str(round(float(v),4))if k.endswith('pct')or k in ['mean_address_tv','recovery']else v for k,v in a.items()],flush=True)
write(R/'coverage_summary.csv',result)
