from nineteen import *
from statistics import median
def byphase():
 out=[];units=[];local=[]
 for part,col,order,tag in [('select','i','hash','preserve'),('check','i','rowhash','bvi_bits'),('ctc','cid','order','ctc')]:
  if part=='select':
   r={(v['i'],'Gate19'if v['code']=='13'else'Wave18'):v for v in tab19(tag)if v['code']in ('0','13')}
  else:r={(v[col],v['label']):v for v in tab19(tag)}
  old={v['i']:v for v in tab18('verified_'+part)if v['label']=='Wave18'}
  a=tab19('detailed_'+part)
  assert len(a)==len(old)==len(set(z['i']for z in a))
  for z in a:
   i=z['i'];src=co[i]if part!='ctc'else r[i,'Current']
   v=r[i,'Gate19'];w=r[i,'Wave18']
   assert v[order]==z['hash'] and w[order]==z['anchor']
   for y in ['frames','n','paths','active']:assert old[i][y]==z[y]
   assert z['full_published']==old[i]['published']
   dif=lambda k:float(v[k])-float(w[k])
   price='cost'if part=='select'else'nominal'
   assert abs(float(z['cost_gate'])-float(v[price]))<1.e-7
   assert abs(float(z['cost_wave'])-float(w[price]))<1.e-7
   assert abs(float(z['loss'])-float(z['immediate'])-float(z['carried']))<1.e-8
   assert abs(float(z['loss'])-sum(float(z['t'+str(j)])for j in range(49)))<1.e-5
   scale=100/int(src['bits'])
   val=lambda k:float(z[k])*scale
   hdr=dict(sample=part,cfg=src['cfg'],seq=src['seq'],i=i,qp=src['qp'])
   out.append(dict(**hdr,active=100*float(z['active'])/float(z['n']),hit=100*float(z['short'])/float(z['n']),continued=100*float(z['continued'])/float(z['n']),alter=100*float(z['changed'])/float(z['n']),updates=100*float(z['published'])/float(z['full_published']),loss=val('loss'),direct=val('immediate'),carried=val('carried'),first=val('first'),ep=val('ep'),payload=dif('payload')*scale,file=0 if part=='select'else dif('bits')*scale))
   units.append(dict(**hdr,**{'t'+str(j):val('t'+str(j))for j in range(49)}))
 summary=report(out,'active hit continued alter updates loss direct carried first ep payload file'.split(),['sample'])
 dest={}
 for r in summary:
  if r['sample']=='select':r['file']=''
 for r in out:
  if r['sample']=='select':r['file']=''
 dest['by_phase']=summary;dest['phase_points']=out;dest['phase_roles']=report(units,['t'+str(j)for j in range(49)],['sample'])
 return dest
def acct():
 a=tab19('times');assert len(a)==216 and sum(int(r['checked'])for r in a)==7020
 d={};summary=[]
 for cid,v in by(a,lambda r:r['cid']).items():
  data=by([t for t in v if t['cycle']!='0'],lambda r:r['label'])
  for w in data.values():
   assert sorted(int(u['order'])for u in w)==[0,0,1,1,2,2,3,3]
   assert [int(u['cycle'])for u in w]==list(range(1,9))
  for name in ['Current','567','Wave18','Gate19']:
   u=[float(x['cpu'])for x in data[name]];z=[float(x['cpu'])for x in data['Wave18']]
   q=next(t for t in tab19('time_points')if t['cid']==cid and t['label']==name)
   assert abs(median(u)-float(q['seconds']))<1.e-9
   assert abs(100*median(u)/median(z)-float(q['vsWave18']))<1.e-8
   if name!='Gate19':continue
   loo=[100*median(u[:j]+u[j+1:])/median(z[:j]+z[j+1:]) for j in range(8)]
   summary.append(dict(cid=cid,seq=q['seq'],cfg=q['cfg'],qp=q['qp'],faster=sum(x<y for x,y in zip(u,z)),pct=100*median(u)/median(z),low=min(loo),high=max(loo)))
 d['sensitivity']=summary
 size={v['label']:v for v in tab18('memory')}
 mem=[size[k].copy()for k in ['567','Wave18']]
 z=size['Wave18'].copy()
 z.update(label='Gate19',selector=845,fixed=47461,object_extra=tab19('detailed_ctc')[0]['object']);mem.append(z)
 assert int(z['fixed'])==sum(int(z[k])for k in ['base','weights','cal','border','selector'])
 d['memory']=mem
 area={v['label']:int(v['fixed'])for v in mem}
 bd={(v['scope'],v['label']):-float(v['bd_611_pct'])for v in tab19('bd_summary')if v['ref']=='Current'}
 tm={(v['cfg'],v['label']):float(v['timepct'])for v in tab19('time_summary')}
 out=[]
 for c,t in [('LB','LB7'),('RA','RAC')]:
  val0=bd[t,'567'];temp=tm[c,'567']-100
  for k in area:
   g=bd[t,k];cost=tm[c,k]-100
   out.append(dict(cfg=c,label=k,gain=g,time=100+cost,bytes=area[k],relative_time=100*g*temp/(cost*val0),relative_storage=100*g*area['567']/(area[k]*val0),equivalent_time=100+g*temp/val0,equivalent_storage=g*area['567']/val0))
 d['efficiency']=out
 s=[]
 for (cfg,base),v in by([v for v in tab19('bd')if v['label']=='Gate19'],lambda r:(r['cfg'],r['ref'])).items():
  y=[float(x['bd_611_pct'])for x in v]
  loo=[mean(y[:i]+y[i+1:])for i in range(len(y))]
  s.append(dict(cfg=cfg,ref=base,points=len(y),avg=mean(y),min_deleted=min(loo),max_deleted=max(loo),wins=sum(u<0 for u in y)))
 d['stability']=s
 catalog=[]
 for k,z in by(tab19('ctc'),lambda r:r['label']).items():
  g=z[0]
  assert len({x['decoder']for x in z})==1 and len(z)==44
  catalog.append(dict(label=k,identity=g['identity'],points=len(z),frames=sum(int(t['checked'])for t in z),reader=g['decoder'],data='frozen new'if k=='Gate19'else'prior verified',plan=sha(pub19/'frozen.json')))
 d['catalog']=catalog
 return d
def run(write=True):
 for k,v in {**byphase(),**acct()}.items():
  if write:save19(k,v)
  else:assert tab19(k)==[{j:str(q)for j,q in r.items()}for r in v],k
if __name__=='__main__':run('check'not in sys.argv)
