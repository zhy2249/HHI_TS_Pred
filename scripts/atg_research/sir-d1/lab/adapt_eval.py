from means import *
def check0():
 data=get('adapt')
 ref=idx(get('fused_points'),'case','method');small=idx(get('replacement_points'),'case','method')
 for q0 in data:
  k=q0['case']
  assert sum(int(q0[x])for x in ('zero','quarter','half','all'))==int(q0['active'])
  if q0['mode']=='D4':
   assert abs(float(q0['hi'])-float(q0['lo']))<1.e-8
   if q0['rule']=='static':assert abs(100*float(q0['lo'])/exp(k)-float(small[k,'D4']['gain567']))<1e-9
  if q0['mode']=='all' and q0['rule']=='static':
   assert abs(100*float(q0['gain'])/exp(k)-float(ref[k,'all']['seq567']))<1e-9
   assert abs(100*float(q0['lo'])/exp(k)-float(ref[k,'all']['low567']))<1e-9
   assert abs(100*float(q0['hi'])/exp(k)-float(ref[k,'all']['high567']))<1e-9
 out=[]
 for key,x in by(data,lambda v:(v['mode'],v['rule'])).items():
  assert len(x)==64
  for (w,c),ks in scopes().items():
   v=weights(ks)
   z=[q0 for q0 in x if q0['case']in ks]
   d=dict(**head(w,c,ks),mode=key[0],rule=key[1],**{i:sum(float(r[i])*100*v[r['case']]/exp(r['case'])for r in z)for i in ['gain','lo','hi']},positive=sum(float(r['lo'])>0 for r in z))
   d.update({field:sum(int(r[field])for r in z)/sum(int(r['active'])for r in z)for field in ['zero','quarter','half','all']})
   out.append(d)
   if w in ('LB7','RAC')and key[1]in ('static','nine','per','delay','upper','prior','slow','late'):print(*key,w,' '.join('%.5f'%d[i]for i in ('gain','lo','hi')),d['positive'])
 save('states',out)
if __name__=='__main__':check0()
