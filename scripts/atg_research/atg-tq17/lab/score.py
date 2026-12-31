from reader import *
def line(i):
 result=[];sc=[];coal=[];ab=[];details=[]
 for b in [0,1]:
  a,v,p=aligned(i,b)
  group={'old':v,'rp':p,'active':trim(v,p,b,'active')}
  w={};fr=a[:,0];fb,ip=frameinfo(i)
  for name,(op,typ,kind)in profiles.items():
   x=group[op];s=award(x,b,typ,kind);u=w[name]=pick0(x,s)
   val=delta(w['A'],u)
   result.append(dict(i=i,b=b,tag=name,**sum0(i,name,fr,val)))
   if name in ['A','Cg','D0','B0','D']:
    for mode in ['raw','local','post','charge','low','high','last']:
     if mode=='last'and i>=23:continue
     X=group['old']
     new=pick0(x,s,mode);old=pick0(X,s*0 if x.shape==X.shape else np.zeros(X.shape[:2]),mode)
     for g1,g0,policy in [(new,old,'reselect'),(u,w['A'],'fixed')]:
      gain=alternative(g0[:,None,:],i,mode)[:,0]-alternative(g1[:,None,:],i,mode)[:,0]
      sc.append(dict(i=i,b=b,tag=name,policy=policy,stage=mode,raw=pct(i,gain.sum()),Is=100*gain[ip[fr]].sum()/fb[ip].sum(),Bs=100*gain[~ip[fr]].sum()/fb[~ip].sum()))
  for key,t,ref in [('BA','B0','A'),('DC','D0','Cg'),('DB','D0','B0'),('CA','Cg','A'),('JC','J0','C')]:
   y=delta(w[ref],w[t]);ab.append(dict(i=i,b=b,tag=key,**sum0(i,key,fr,y)))
  y=delta(w['Cg'],w['D0'])-delta(w['A'],w['B0'])
  ab.append(dict(i=i,b=b,tag='interaction',**sum0(i,'inter',fr,y)))
  for g1,g0 in [('D0','Cg'),('B0','A')]:
   op,typ,kind=profiles[g1];x=group[op];s=award(x,b,typ,kind)
   fees=x[:,:,0];id0=fees.argmin(1);id1=(fees-s).argmin(1);ar=np.arange(len(a))
   base=fees[ar,id0];inc=s[ar,id1]+base-fees[ar,id1];oldaddr=x[:,:,9].astype(int)+1
   # Only one word per explicit slot and exact geometry (DCT slot always available)
   code=oldaddr*2+x[:,:,13].astype(int)
   tmp=np.full((len(x),14),1e18);np.minimum.at(tmp,(ar[:,None],code),fees)
   single=np.where(fees==tmp[ar[:,None],code],fees-s,1e18).min(1)
   assert (base-single<=inc+1e-7).all()
   had=s[ar,id0]==2;paid=s[ar,id1]==2
   y0=np.minimum(2,np.maximum(0,s[ar,id0]))
   A=2*had;B=np.maximum(inc-A,0);C=np.maximum(A-inc,0)
   assert np.allclose(inc,A+B-C)
   X=w[g0];Y=w[g1];cross=X[:,9]!=Y[:,9];m=~cross & (X[:,13]==Y[:,13])
   for part,sel in [('all',fr>=0),('first',fr==0),('i',ip[fr]),('b',~ip[fr])]:
    wgt=lambda u:pct(i,u[sel].sum())
    coal.append(dict(i=i,b=b,tag=g1,part=part,raw=wgt(inc),natural=wgt(A),recovered=wgt(B),lost=wgt(C),single=wgt(base-single),diversity=wgt(single+inc-base),within=wgt(inc*m),switch=wgt(inc*cross),shape=wgt(inc*(~cross & ~m)),gross=wgt(2*paid),extra=wgt(fees[ar,id1]-base),tx=sum(paid&sel),hits=sum(had&sel),cnt=sum(sel),changed=sum((id1!=id0)&sel)))
   if g1=='D0':
    for cat,flag in [('hit',had),('repair',(inc>0)&~had&m),('basis',(inc>0)&cross),('loss',inc<0)]:
     if not flag.any():continue
     j=np.flatnonzero(flag)[0]
     item=dict(i=i,b=b,cat=cat,uid=a[j,13],poc=fr[j],n=int(a[j,1]*a[j,2]),net=inc[j])
     for nm,ans in [('prev',X[j]),('new',Y[j])]:
      item.update({nm+k:ans[q]for k,q in zip(['_J','_slot','_K','_s','_h','_fee','_saved','_atom'],[0,9,6,10,11,12,14,13])})
     details.append(item)
 return result,ab,sc,coal,details
def combine(z,keys,skip):
 x=[];d={}
 for t in z:
  k=tuple(t[c]for c in ['i']+keys);s=d.setdefault(k,[])
  s.append(t)
 for k,v in d.items():
  assert len(v)==2 and [q['b']for q in v]==[0,1]
  x.append(dict(i=k[0],case=rows[k[0]]['case'],**dict(zip(keys,k[1:])),**{j:sum(q[j]for q in v)for j in list(v[0])[skip:]}))
 return x
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:v=list(ex.map(line,ids()))
 for j,(name,keys)in enumerate([('points',['tag']),('ablation',['tag']),('pricing',['tag','policy','stage']),('decompose',['tag','part'])]):
  s=sum([t[j] for t in v],[]);z=combine(s,keys,2+len(keys))
  write(name+'_split',s);write(name,z)
  if name=='pricing':z=[t for t in z if t['stage']!='last']
  r=average(z,name+'_mean',keys,list(z[0])[2+len(keys):])
  for t in r:
   if name in ['points','ablation'] and t['split']in ['eval','L26'] and t['tag'] in ['A','B0','C','Cg','D0','B','D','J0','D1','Bs','BA','DC','CA','DB','interaction','F0','F','Bh','G']:print(name,t['split'],t['tag'],np.round([t[k] for k in ['raw','local','post','alt','first','Is','Is_f','Bs']],5),flush=True)
 write('witness',sum([t[4]for t in v],[]))
