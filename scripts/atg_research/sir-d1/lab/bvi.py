from base import *
import numpy as np
from fused_design import profiles0
def selection():
 bvi=q2('inputs');assert len(bvi)==137
 assert len({z['seq']for z in bvi if z['role']=='screen'})==23
 assert len({z['seq']for z in bvi if z['role']=='bvi_check'})==6
 assert not {v['seq']for v in bvi}&{v['seq']for v in get('cases')}
 assert not {v['source']for v in bvi}&{v['source']for v in get('cases')}
 w=idx(q2('wire'),'case')
 ds=idx(q2('development'),'name')
 mf=idx(q2('features'),'f','idx')
 tables={};gate={}
 for g,p0 in [('2','Q06_dev_Fine'),('3','Q14_dev_Balance')]:
  assert 'p.history&65535'in mf[g,'37']['expr']and 'p.history>>16'in mf[g,'38']['expr']
  gate[g]=[x['gate']=='A'for x in q2('dictionary')if x['family']==g]
  for method,name in [('508',p0),('567',p0.split('_dev')[0]+'_dev_Positive')]:
   model=q/'models'/name;assert ds[name,]['model']==sha(model)
   cp0=meta/name
   if not cp0.exists():shutil.copyfile(model,cp0)
   head,*items=[list(map(int,x.split()))for x in model.read_text().splitlines()]
   assert head[0]==int(g)
   tables[g,method]=(head[1],items)
 maps=sparse()[1];odds=np.array(maps).reshape((97,512))
 targets=['all','fixed','low','tiny','smallPre','tinyPre']
 arr={};pre={}
 for name,early,_,m0 in profiles0():
  if name not in targets:continue
  t0=np.zeros((1362,2,2726),dtype='i1')
  for (c,j,h),v in m0.items():
   if j<2:
    if early and j==0:t0[c,j,h*2:h*2+2]=v
    else:t0[c,j,h]=v
  arr[name]=t0;pre[name]=early
 rows=[]
 from replacement import plans
 for name,early,values in plans():
  if name not in ('D4','D4y','D2','C0','full','keep14'):continue
  z=np.zeros((1362,2,2726),dtype='i1')
  for (c,j,h),v in values.items():
   if j>=2:continue
   if early and j==0:z[c,j,h*2:h*2+2]=v
   else:z[c,j,h]=v
  arr[name]=z;pre[name]=early;targets.append(name)
 for k,z in enumerate(bvi):
  case=z['case']
  for g,ww,channels in [('2',33,154),('3',34,162)]:
   a=q/'raw'/case/f'g{g}.dat';b=q/'wire'/case/f'g{g}.dat'
   assert sha(a)==z['h'+g]and sha(b)==w[case,]['h'+g]
   x=np.memmap(a,dtype='u1',mode='r').reshape((-1,ww+8+2*channels));y=np.memmap(b,dtype='u1',mode='r').reshape((-1,len(gate[g])+8))
   assert np.array_equal(x[:,:ww+8],y[:,:ww+8])
   h=x[:,ww+8+2*37:ww+8+2*39].copy().view('<u2')
   assert np.all(h<2726)
   n=np.array(list(map(int,z['count'+g].split())))
   kept=np.array(list(map(int,z['kept'+g].split())))
   mask=y[:,6].astype(int);flag=y[:,7];assert np.array_equal(kept,np.bincount(mask,minlength=4))
   def u16(j):return y[:,j].astype('i4')+256*y[:,j+1].astype('i4')
   c=u16(0)&2047;raw=u16(2);symbol=u16(0)>>11
   wt=np.divide(n,kept,out=np.zeros(4),where=kept>0)[mask];assert abs(wt.sum()-n.sum())<1e-5
   def fee(r):return -np.log2(np.where(symbol,2*r+1,1023-2*r)/1024)
   delta={}
   for name in targets:
    coeff=arr[name]
    s=coeff[c,0,h[:,0]].astype('i4')+coeff[c,1,h[:,1]]
    if name=='all':delta['full12']=s.clip(-48,48)
    div=8 if pre[name]else 4
    delta[name]=np.sign(s)*((abs(s)+div//2)//div)
   for target in ('508','567'):
    cap,tabs=tables[g,target];d=np.zeros(len(y),dtype='i4')
    for j,line in enumerate(tabs):
     col=line[0];mode=np.array(line[1:5],dtype='i4')[mask]
     if gate[g][col]:mode=mode*((flag&1)!=0)
     if j>=cap:mode=mode*((flag&2)==0)
     d+=mode*line[5]*(np.asarray(line[7:],dtype='i4')[y[:,8+col]]-line[6])
    s=((d+194).clip(0,384)>>2);f0=fee(odds[s,raw])
    saved={n0:(f0-fee(odds[(s+v).clip(0,96),raw]))*wt for n0,v in delta.items()}
    for part in range(4):
     use=mask==part
     if n[part]:
      rows.append(dict(case=case,role=z['role'],seq=z['seq'],cfg=z['cfg'],qp=z['qp'],group=g,version=target,part=part,n=n[part],kept=kept[part],base=(wt*f0)[use].sum(),**{k:v[use].sum()for k,v in saved.items()}))
   del x,y
  if k%25==0:print(k,flush=True)
 save('bvi_points',rows);save('bvi_sources',[dict(case=u['case'],role=u['role'],seq=u['seq'],cfg=u['cfg'],source=u['source'],raw06=u['h2'],raw14=u['h3'],wire06=w[u['case'],]['h2'],wire14=w[u['case'],]['h3'])for u in bvi])
def summary():
 rows=get('bvi_points');out=[]
 for key,rr in by(rows,lambda x:(x['role'],x['cfg'],x['version'])).items():
  for g in ('2','3','joint'):
   xx=[q for q in rr if g=='joint'or q['group']==g]
   groups=by(xx,lambda q:q['seq'])
   for mode in ['full12','all','fixed','low','tiny','smallPre','tinyPre','D4','D4y','D2','C0','full','keep14']:
    mass=sum(float(q['n'])for q in xx)
    bits=sum(float(q[mode])for q in xx)
    sw=[sum(float(z[mode])for z in y)for y in groups.values()]
    row=dict(role=key[0],cfg=key[1],version=key[2],reader=g,policy=mode,events=int(mass),sample=sum(int(q['kept'])for q in xx),saved_bits=bits,per_million=1e6*bits/mass,better=sum(s>0 for s in sw),seqs=len(groups))
    out.append(row)
    if key[0]=='bvi_check' and key[2]=='567' and g=='2' and mode in ('full12','all','smallPre','D4','D4y','D2','C0','full'):print(key[1],g,mode,round(row['per_million'],2),row['better'],row['seqs'])
 save('bvi',out)
if __name__=='__main__':selection();summary()
