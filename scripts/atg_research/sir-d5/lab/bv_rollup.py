from base import *
tags=['A','A75D25','A50D50','A25D75','D']
families=['N0'+str(i+1)for i in range(9)]+['EP']
metrics=['base','total','inc','relative','ep','reg','first','later','gap','ep_frac','reads']+families
def foldstat(v):
 groups=by(v,lambda x:x['seq'])
 def avg(k):return mean(mean(x[k]for x in z)for z in groups.values())
 sd=[mean(x['inc']for x in z)for z in groups.values()]
 return dict(n=len(v),clips=len(groups),**{k:avg(k)for k in metrics},min_inc=min(a['inc']for a in v),max_inc=max(a['inc']for a in v),worst_clip=min(sd),win=sum(x['inc']>0 for x in v),over=sum(x['total']>=3 for x in v),positive=sum(s>0 for s in sd))
def stats():
 f=pointer(meta/'bv_freeze.json');pick=f['mix']
 recording=get('bv_test')
 assert len(recording)==64*38
 tasks=get('targets')+[dict(id='37',unit='EP',key='EP',label='旁路')]
 guard=idx(get('bv_guard'),'id')
 panel=idx(get('panel'),'cid');ref=idx(get('quality'),'cid')
 out=[];roles=[];selected=[]
 for (i,),item in panel.items():
  z=sorted([r for r in recording if r['id']==i],key=lambda r:int(r['task']))
  assert [int(r['task'])for r in z]==list(range(38))
  base=int(item['ref_bits']);den=100/base
  def v(name):return sum(float(q[name])for q in z)
  a=v('current');b=v('original')
  expected=float(ref[i,]['original']);check=guard[i,]
  assert abs((a-b)*den-expected)<1.e-7,(i,expected,(a-b)*den)
  assert int(check['frames'])==int(item['frames']) and int(check['n'])==v('n')==int(ref[i,]['total'])
  assert int(check['reads'])==int(ref[i,]['reads']) and int(check['matched'])==int(ref[i,]['present'])
  assert int(z[-1]['n'])==int(ref[i,]['ep']) and float(z[-1]['current'])==float(z[-1]['original'])==int(z[-1]['n'])
  for j,model in enumerate(tags):
   tag=str(j);s='c'+tag;cost=v(s);val=(b-cost)*den
   detail=dict(cid=i,case=item['case'],cfg=item['cfg'],seq=item['seq'],window=item['window'],start=item['start'],frames=item['frames'],qp=item['qp'],split=item['split'],model=model,picked=int(j==pick),bits=base,raw=a,old=b,cost=cost,base=(a-b)*den,total=(a-cost)*den,inc=val,relative=val/(1-(a-b)/base),ep=(float(z[-1]['original'])-float(z[-1][s]))*den)
   detail['reg']=val-detail['ep']
   # first/later refer to the candidate vs 567; the original opening cost comes from independent running sums.
   first=(float(check['first_old'])-v('first'+tag))*den
   detail.update(first=first,later=val-first,gap=3-detail['total'],ep_frac=int(z[-1]['n'])*den,reads=int(check['reads'])/v('n'))
   for nm in families:detail[nm]=0.
   for t0,r in zip(tasks,z):
    inc=(float(r['original'])-float(r[s]))*den
    detail[t0['unit']]+=inc
    if j==pick:roles.append(dict(cid=i,cfg=item['cfg'],seq=item['seq'],qp=item['qp'],unit=t0['unit'],key=t0['key'],label=t0['label'],n=int(r['n']),switched=int(r['changed'+tag]),base=(float(r['current'])-float(r['original']))*den,inc=inc,total=(float(r['current'])-float(r[s]))*den))
   assert abs(sum(detail[k]for k in families)-detail['inc'])<1.e-7
   assert abs(detail['total']-detail['base']-detail['inc'])<1.e-7
   out.append(detail)
   if j==pick:selected.append(detail)
 save('bv_points',out);save('bv_primary',selected);save('bv_tasks',roles)
 # Scope membership is pre-defined by the historical input, including adverse points.
 cset={'BasketballDrill','BQMall','RaceHorsesC','PartyScene'}
 summaries=[];members=[];units=[]
 for cfg in ('LB','RA'):
  for scope in ['core','old_audit','all','C','E','D','extra','main']:
   def take(r):
    if r['cfg']!=cfg:return False
    if scope=='core':return (r['window']!='extra' if cfg=='LB' else r['seq'] in cset)
    if scope=='all':return True
    if scope=='old_audit':return r['split']=='audit'
    if scope in ('extra','main'):return r['window']==scope
    if cfg=='LB' and r['window']=='extra':return False
    return scope==('C'if r['seq']in cset else 'D' if r['seq'] in {'BlowingBubbles','BQSquare'}else 'E')
   subset=list(filter(take,selected))
   if not subset:continue
   if scope=='core':assert len(subset)==(28 if cfg=='LB'else 16)
   members.extend(dict(scope=scope,cfg=cfg,cid=x['cid'])for x in subset)
   for tag in tags:
    tmp=[x for x in out if take(x) and x['model']==tag]
    s=dict(scope=scope,cfg=cfg,model=tag,picked=int(tag==tags[pick]),**foldstat(tmp));summaries.append(s)
    if tag==tags[pick] and scope in ('core','old_audit','all'):
     print(cfg,scope,tag,*(round(s[j],5)for j in ['base','total','inc','ep','reg','first','later','min_inc']),s['win'],s['over'])
   ids={x['cid']for x in subset};u=[x for x in roles if x['cid']in ids]
   for t0 in tasks:
    data=[q for q in u if q['key']==t0['key']]
    units.append(dict(scope=scope,cfg=cfg,key=t0['key'],unit=t0['unit'],label=t0['label'],n=sum(r['n']for r in data),switched=sum(r['switched']for r in data),**{k:mean(mean(x[k]for x in group)for group in by(data,lambda a:a['seq']).values())for k in ['base','inc','total']}))
 save('bv_scope',members);save('bv_summary',summaries);save('bv_units',units)
 save('bv_show',[v for v in summaries if v['picked']])
 save('bv_sequence',[dict(cfg=k[0],seq=k[1],window=k[2],**foldstat(rows))for k,rows in by(selected,lambda r:(r['cfg'],r['seq'],r['window'])).items()])
 core={r['cid']for r in members if r['scope']=='core'}
 save('bv_qp',[dict(cfg=k[0],qp=k[1],**foldstat(rows))for k,rows in sorted(by([x for x in selected if x['cid']in core],lambda x:(x['cfg'],x['qp'])).items())])
def devlog():
 v=get('bv_full');ds=[]
 for r in get('bvi'):
  if r['fold']!='dev':continue
  data=[v0 for v0 in v if v0['id']==r['i']]
  assert len(data)==38
  def cost(k):return sum(float(x[k])for x in data)*100/int(r['bits'])
  ds.append(dict(i=r['i'],case=r['case'],seq=r['seq'],cfg=r['cfg'],qp=r['qp'],frames=r['frames'],base=cost('current')-cost('original'),**{tag:cost('original')-cost('c'+str(j))for j,tag in enumerate(tags)}))
 save('bv_development',ds)
if __name__=='__main__':stats();devlog()
