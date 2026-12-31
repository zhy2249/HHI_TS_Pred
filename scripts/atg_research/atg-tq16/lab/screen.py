from stress import *
def bundle_gate(i):
 all0=[]
 for b in [0,1]:
  orig,keep,y,m=rp(i,b);N=len(m);x=pick(orig);reserve=pick(keep)
  o=x[:,0];p=reserve[:,0];sz=m[:,1]*m[:,2]
  filled=len(y[0]);rem=np.array([2,23]) if b else np.array([14])
  assert np.allclose(pick(np.delete(orig,rem,axis=1))[:,0],p)
  loss=orig[:,rem,0]-o[:,None]
  active=(orig[:,:,0].argmin(1)[:,None]==rem[None,:])
  # Screening index. One check per suppressed previous endpoint. Only the observed incumbent and alternate endpoint scores enter.
  for rule,gate in [('empty',np.zeros_like(active)),('displaced',active),('half',loss<=.5),('one',loss<=1),('two',loss<=2),('four',loss<=4),('any',loss<=1e10),('all',np.ones_like(active))]:
   flag=y.copy();flag[:,:,0]+=1e19*(~gate)
   win=select(reserve,pick(flag));dif=x-win
   sep=np.where(gate,y[:,:,0],1e20)
   assert np.allclose(dif[:,0],o-np.minimum(p,sep.min(1)))
   if rule=='displaced':assert gate.sum(1).max()<=1
   calls=int(gate.sum());oldCalls=int(sz.sum()*(5+b*2))
   all0.append(dict(i=i,b=b,rule=rule,eligible=N,calls=calls,units=int(sz@gate.sum(1)),ref=oldCalls,raw=pct(i,dif[:,0].sum()),local=pct(i,dif[:,1].sum()),post=pct(i,dif[:,2].sum()),alt=pct(i,dif[:,4].sum()),wins=int(sum(win[:,0]<p-1e-8))))
 return all0
def run():
 with ProcessPoolExecutor(5)as ex:data=sum(ex.map(bundle_gate,ids()),[])
 write('filter_components',data)
 z=[]
 for l,r in zip(data[:8],data[8:16]):assert l['rule']==r['rule']
 for i in ids():
  tt=[u for u in data if u['i']==i]
  for l,r in zip(tt[:8],tt[8:]):
   assert l['rule']==r['rule']
   a={k:l[k]+r[k]for k in list(l)[3:]}
   z.append(dict(i=i,rule=l['rule'],**a,work=100*a['units']/a['ref']))
 write('filter',z);r=average(z,'filter_mean',['rule'],list(z[0])[2:])
 for t in r:
  if t['split']in ['eval','L26']:print(t['split'],t['rule'],np.round([t[k]for k in ['work','raw','local','post','alt']],5),round(max(p['work']for p in z if p['rule']==t['rule']and p['i']in groups()[t['split']]),4))
if __name__=='__main__':run()
