from means import *
from fused_design import mixbase,counts0
from replacement import plans
import numpy as np
def verify():
 old=by(get('rom'),lambda r:r['model']);rr=idx(get('replacement_points'),'case','method')
 sums=[]
 ver=idx(get('pair_points'),'case','variant')
 seqlist=idx(get('scales'),'case')
 for name,observed in old.items():
  assert len(observed)==64
  for r in observed:
   k=r['case'];d=rr[k,'D4'];x=d if name=='D4'else ver[k,name]
   assert all(abs(100*float(r[tag])/exp(k)-float(x[tag]))<1e-8 for tag in ('gain508','gain567'))
   assert int(r['truth_changes'])==int(0 if name=='D4'else x['truth_swaps'])
   assert r['touched']==d['enabled']
   if name=='D4':assert r['probes']==d['filter']
  for (w,c),ks in scopes().items():
   a=[r for r in observed if r['case']in ks];mass=weights(ks)
   total=sum(int(seqlist[k,]['n'])for k in ks)
   tot=lambda tag:sum(int(r[tag])for r in a)
   probes=tot('probes');gross=tot('touched');prev=sum(int(rr[k,'D4']['removed'])for k in ks)
   n=sum(float(r['gain567'])>0 for r in a)
   seq=by(a,lambda r:cases[r['case']]['seq'])
   seqs=[mean(100*float(x['gain567'])/exp(x['case']) for x in v)for v in seq.values()]
   z=dict(model=name,**head(w,c,ks),regular=total,active=gross/total,lookups=probes/total,removed=prev/total,net=(probes-prev)/total,read32=tot('w32')/total,select=tot('truth_changes')/total,data_B=(probes+tot('w32'))*2/total,metadata_B=(total+gross*20)/total,peak=max(int(v['peak'])for v in a),pos=n,winseq=sum(u>0 for u in seqs),minseq=min(seqs),maxseq=max(seqs),worst=min(100*float(x['gain567'])/exp(x['case'])for x in a))
   for key in ['gain508','gain567']:z[key]=sum(100*float(v[key])*mass[v['case']]/exp(v['case'])for v in a)
   sums.append(z)
   if w in ('LB7','RAC','outside'):print(name,w,c,z['pos'],z['winseq'],*(round(z[j],5)for j in ('gain567','net','select','read32','data_B','metadata_B','worst')))
 save('packed_check',sums)
 align=idx(q2('activity'),'case','bank','part')
 for r in get('align'):
  g=int(r['part']);s=align[r['case'],str(dict(S=[2,22],V=[16,35])[r['variant']][g//4]),r['part']]
  assert (r['n'],r['loads'],r['changed'])==(s['events'],s['loads'],s['changed'])
 assert len(get('align'))==1024
 for row in get('files'):assert sha(meta/row['file'])==row['sha256']
 # Validate independent node-wise weights and signal/flow records.
 obs=idx(get('parts'),'case','version','task');q1=idx(loadfile(directory/'nj3/tasks/atg_readers_points.csv'),'case')
 for k in cases:
  for v in ['508','567']:
   assert sum(int(obs[k,v,str(i)]['n'])for i in range(37))==int(q1[k,]['regular'])
   z=obs[k,v,'31']
   assert int(z['n'])==int(q1[k,]['target'])
   assert abs(float(z['naive'])-float(q1[k,]['nominal_bits_saved']))<1.e-7
   assert not int(z['corrected'])
   assert abs(float(z['naive'])-float(z['hist_vs_raw']))<1.e-7
 b0=mixbase();abc=[]
 for n in ['both','D4','D2','D0','common','compact']:
  a0=np.array(b0)if n=='both'else np.fromfile(meta/(n+'.dat'),dtype='<u2').reshape((4,-1))
  caps=[int(max(x))+1 for x in a0];width=list(map(lg,caps))
  first=2726*width[0];back=sum(12*k for k in caps)
  turns=sum(caps[i]*width[i+1]for i in range(3))
  for v,w0 in zip(a0,a0[1:]):
   x={}
   for q0,y in zip(v,w0):assert x.setdefault(int(q0),int(y))==int(y)
  reps=[]
  for i,y in enumerate(a0):
   u=np.unique(y,return_index=True)[1]
   assert np.array_equal(y[u[y]],y)
   assert np.array_equal(b0[i][u[y]],b0[i])
   reps.append([int(x)+int(x>0)for x in u])
  abc.append(dict(method=n,classes=' '.join(map(str,caps)),slots=sum(width),translator=(first+7)//8,parent=(turns+7)//8,representatives=(back+7)//8,packed_B=(first+turns+back+7)//8,software_B=2*(2726+sum(caps)+sum(caps[:3]))))
 save('state_layout',abc)
 print('checked')
if __name__=='__main__':verify()
