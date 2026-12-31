from choices import *
allm=get('base_models')+get('cross_models');p0=points();routes={q['alias']:q['used']for q in get('routes')}
info={r['name']:r for r in allm}
def idstr(h):
 if h=='Current':return h
 q=info[h];t=int(q['task']);g=int(q['source']);s=int(q['mask'])
 if g:
  model='ABC'[g-1]
  if t in bins and s:
   if s==full(t):return f'N{t}-{model}'
   return f'N{t}.'+''.join(str(i+1)for i in range(len(bins[t])) if s>>i&1)+f'-{model}'
  if 'less' in h:return model+'-去N'+str(t)
  return model+('-完整' if t==0 else '-六项')
 return h.replace('_drop','-去N')
def meta_route(q):
 r=q['route'];return ' / '.join(r[i.start:i.stop]for i in bins.values())
def overview():
 pairrows=[];single=[];direct={};table=[];m0=idx(arch('overview'),'method');ts=idx(arch('timing'),'method','cfg')
 def comp(x,y,c):
  k=x,y,c
  if k not in direct:
   a=[getcurve(p0,x,y,c,z)for z in seqs]
   no_signal=cost(p0,x,c,free=True,ref=y)
   for z in a:single.append(dict(trial=idstr(x),ref=idstr(y),cfg=c,**z))
   r=dict(trial=idstr(x),ref=idstr(y),cfg=c,**{m:stats.mean(v[m]for v in a)for m in metrics},BQMall=a[0][metrics[-1]],Johnny=a[1][metrics[-1]],wins=sum(z['wins']for z in a),no_signal=no_signal)
   pairrows.append(r);direct[k]=r
  return direct[k][metrics[-1]]
 for q in allm:
  u=q['name'];t=int(q['task']);g=int(q['source']);m=int(q['mask'])
  r=dict(id=idstr(u),**q,layout=meta_route(q))
  for c in cfgs:
   v=comp(u,'Current',c)
   if int(q['mode'])<=24:assert abs(float(m0[u,][c])-v)<1e-7
   z=direct[u,'Current',c]
   r.update({c+'_bd':v,c+'_wins':z['wins'],c+'_raw':z['no_signal'],c+'_BQMall':z['BQMall'],c+'_Johnny':z['Johnny'],c+'_cpu_ER1':ts[u,c]['ratio']if int(q['mode'])<=24 else''})
   if g:
    if t in bins and m:
     parent0=groupkey(g,t)
     if u!=parent0:comp(parent0,u,c);comp(u,parent0,c)
     for j in range(len(bins[t])):
      if m>>j&1:comp(u,unitkey(g,t,m^(1<<j))if m!=(1<<j)else'Current',c)
    elif 'less' in u:comp(groupkey(g,7),u,c);comp(u,groupkey(g,7),c)
   elif '_drop'in u:comp('X5',u,c);comp(u,'X5',c)
   elif not t:
    for g0 in cohorts:comp(u,groupkey(g0,7),c)
    for ref in ['X2','X3','X5']:
     if u!=ref:comp(u,ref,c)
  table.append(r)
 assert len(set(r['id']for r in table))==len(table)
 dim=idx(table,'name')
 for c in cfgs:
  for g in cohorts:
   for h in cohorts:
    if g!=h:
     for t in range(8):comp(groupkey(g,t),groupkey(h,t),c)
 stats0=get('usage');usage=cc.defaultdict(list)
 for x in stats0:usage[int(x['group']),int(x['atom'])].append(x)
 def chosen(i,g,c):
  return [r for r in usage[g,i] if r['cfg']==c]
 def modelcost(q,c):
  runs=[(i,int(g))for i,g in enumerate(q['route'])if g!='0']
  counts=[y for i,g in runs for y in chosen(i,g,c)]
  blocks={(int(y['group']),int(a))for y in counts for a in y['used'].split()}
  weight=sum(32 if g==2 or g==3 and a<292 else 64 for g,a in blocks)
  n=sum(int(y['events'])for y in counts);reads=sum(int(y['tables_read'])for y in counts)
  return dict(id=idstr(q['name']),cfg=c,events=n,scored=sum(int(v['applied'])for v in counts),reads=reads,reads_per_active_span=reads/n if n else'',per_regular=reads/sum(int(x['regular'])for x in get('aligned')if cat[x['case']]['config']==c),peak=max(int(v['peak'])for v in counts),tables_used=len(blocks),weight_B=weight,slots=sum(int(x['feedback'])for x in counts))
 write(tables/'cost.csv',[modelcost(q,c)for q in allm for c in cfgs])
 arms=[];coarse=[];margins=[];rank=[]
 for t,ii in bins.items():
  for g in cohorts:
   u=groupkey(g,t);row=dict(task=f'N{t}',syntax=labels[t],id=idstr(u),mode=dim[u,]['mode'])
   for c in cfgs:
    row[c]=comp(u,'Current',c);row[c+'_time']=float(ts[u,c]['ratio']);row[c+'_last']=comp(groupkey(g,7),f'G{g}_less{t}',c)
   coarse.append(row)
  for i in ii:
   bit=1<<(i-ii.start)
   best=dict(atom=atom(i),syntax=names[i]);values={}
   for g in cohorts:
    k=unitkey(g,t,bit);f=groupkey(g,t);other=unitkey(g,t,full(t)^bit)
    r=dict(atom=atom(i),syntax=names[i],id=idstr(k),mode=dim[k,]['mode'],parent=idstr(f),drop=idstr(other))
    for c in cfgs:
     old=comp(k,'Current',c);last=comp(f,other,c);loss=comp(other,f,c)
     r[c]=best[c+'_'+str(g)]=old;r[c+'_no_signal']=direct[k,'Current',c]['no_signal']
     r[c+'_last']=last;r[c+'_drop']=loss
     z=[]
     for s in range(full(t)):
      if s&bit:continue
      a=unitkey(g,t,s|bit);b=unitkey(g,t,s) if s else'Current'
      change=comp(a,b,c)
      z.append(change)
      margins.append(dict(atom=atom(i),provider=g,cfg=c,after=idstr(a),before=idstr(b),bd=change))
     r[c+'_win']=sum(v<0 for v in z);r[c+'_of']=len(z)
    r['avg']=.5*(r['LB']+r['RA']);values[g]=r;arms.append(r)
   best['LB_pick']=min(values.values(),key=lambda x:x['LB'])['id']
   best['RA_pick']=min(values.values(),key=lambda x:x['RA'])['id']
   best['common']=min(values.values(),key=lambda x:x['avg'])['id']
   best['mixed']=info['X5']['route'][i]
   rank.append(best)
 cross=[]
 for name in ('X1','X2','X3','X5','X6','S1'):
  for c in cfgs:
   u=routes[name];r=dict(name=name,cfg=c,layout=meta_route(info[u]),current=comp(u,'Current',c))
   for g in cohorts:r['vs_'+str(g)]=comp(u,groupkey(g,7),c)
   r['vs_X3']=comp(u,'X3',c);r['wins']=direct[u,groupkey(3,7),c]['wins'];cross.append(r)
 test=[]
 for which in ['F','S']:
  for c in cfgs:
   for base0 in ['Current',groupkey(3,7),'X3']:
    ev=[]
    for z,v in enumerate(seqs):
     choice=routes[which+str(2-z)]
     ev.append(getcurve(p0,choice,base0,c,v)[metrics[-1]])
    test.append(dict(plan=which,cfg=c,ref=idstr(base0),BQMall=ev[0],Johnny=ev[1],mean=stats.mean(ev),selected_BQMall=routes[which+'2'],selected_Johnny=routes[which+'1']))
 out=[]
 for q in get('base_points')+get('cross_points'):
  out.append(dict(id=idstr(q['method']),**q))
 write(tables/'points.csv',out)
 for name0,z in [('versions',table),('direct',pairrows),('curves',single),('tasks',coarse),('parts',arms),('margins',margins),('choices',rank),('mix',cross),('fold',test)]:
  write(tables/(name0+'.csv'),z)
 assert len(out)==210*16 and len(arms)==60
 print(len(out),len(pairrows),len(single))
if __name__=='__main__':overview()

