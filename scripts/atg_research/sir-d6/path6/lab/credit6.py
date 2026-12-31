from six import *
names=['Current','567','C8','Drift16','Fold16']
def credit():
 ctr={(r['cid'],r['label']):r for r in take('ctc')}
 groups={z['id']:z for z in read(d5/'tables/targets.csv')}
 groups['37']=dict(key='EP',unit='EP',label='旁路')
 confirm=take('confirm');cost=take('cost')
 assert len(confirm)==220 and len(cost)==44*76
 billed=by(cost,lambda z:z['cid'])
 for r in confirm:
  label=names[int(r['model'])]
  a=ctr[r['cid'],label]
  assert r['order']==a['order'] and a['payload']==r['payload'] and a['events']==r['n']
  assert abs(sum(float(v[label])for v in billed[r['cid']])-float(r['wide']))<.00000005
  assert r['ordered']==a['nominal']
 fee=[];point=[];traffic=[]
 for cid,table in billed.items():
  meta=ctr[cid,'Current'];den=int(meta['bits']);a=dict(cid=cid,cfg=meta['cfg'],seq=meta['seq'],qp=meta['qp']);sums=[]
  assert len(table)==76
  for k,t in by(table,lambda u:u['role']).items():
   info=groups[k]
   def pay(ref,name,kind='',j='-'):
    return 100*sum(float(r[kind+ref])-float(r[kind+name])for r in t if j=='-'or r['after']==j)/den
   u=dict(**a,key=info['key'],unit=info['unit'],title=info['label'],events=sum(int(x['n'])for x in t),changed=sum(int(x['changed'])for x in t),
    base=pay('Current','567'),prev=pay('567','C8'),gain=pay('C8','Drift16'),light=pay('C8','Fold16'),initial=pay('C8','Drift16','','0'),later=pay('C8','Drift16','','1'),integer=pay('C8','Drift16','range'),fold_only=pay('C8','fold_pre'),joint=pay('C8','Fold16')-pay('C8','Drift16')-pay('C8','fold_pre'),fold_integer=pay('C8','Fold16','range'))
   fee.append(u);sums.append(u)
  v={k:sum(q[k]for q in sums)for k in ('base','prev','gain','light','initial','later','integer','fold_only','joint','fold_integer')}
  before=ctr[cid,'C8'];after=ctr[cid,'Drift16']
  v['actual']=100*(int(before['bits'])-int(after['bits']))/den
  v['fold_actual']=100*(int(before['bits'])-int(ctr[cid,'Fold16']['bits']))/den
  v['difference']=v['actual']-v['integer']
  v['payload']=100*(int(before['payload'])-int(after['payload']))/den
  v['order']=100*(int(before['bits'])-int(after['bits']))/int(before['bits'])
  assert abs(v['gain']-v['initial']-v['later'])<1.e-7
  assert abs(v['gain']-100*(float(before['nominal'])-float(after['nominal']))/den)<1.e-7
  point.append(dict(**a,**v))
  b,=[r for r in confirm if r['cid']==cid and r['model']=='3']
  count=lambda t:int(b[t])
  old=16*count('active')-10*count('repeat')
  new=16*count('valid')
  ct=lambda k:sum(int(v[k])for v in table)
  assert ct('fold_write')==count('active')-count('repeat')
  traffic.append(dict(**a,fold_writes=ct('fold_write'),clamps=ct('clamped'),saturation=ct('hit'),steps=ct('abs_movement'),changed=ct('changed'),events=count('n'),triggered=count('active'),base_reads=old,node_reads=new,nodes=count('valid'),growth=100*new/old,scale=count('active')/max(1,count('valid')),extra_structural=count('structural'),extra_readout=count('active')-count('structural')))
 export('ctc_scope',traffic);export('credit_points',fee);export('cost_points',point)
 cols=['base','prev','gain','light','initial','later','integer','fold_only','joint','fold_integer']
 units=[]
 for (_,unit),q in by(fee,lambda v:(v['cid'],v['unit'])).items():
  v=q[0]
  units.append(dict(seq=v['seq'],cfg=v['cfg'],qp=v['qp'],unit=unit,**{k:sum(z[k]for z in q)for k in cols}))
 export('unit_points',units)
 for tag,data,keys in [('credit_tasks',fee,['key','unit','title']),('credit_units',units,['unit']),('credit_clips',units,['seq','unit'])]:export(tag,report(data,cols,keys))
 roll=report(point,cols+['actual','fold_actual','order','difference','payload'],['seq']);export('cash',roll)
 for cfg in ['LB','RA']:
  show=[r for r in roll if r['cfg']==cfg]
  print(cfg,[(k,round(mean(v[k]for v in show),5))for k in ['gain','initial','later','integer','payload','actual']])
  print('parts',[(v['unit'],round(float(v['gain']),5))for v in take('credit_units')if v['cfg']==cfg])
if __name__=='__main__':credit()

