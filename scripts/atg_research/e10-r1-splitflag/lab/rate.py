from play import *
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
cfgs=['LB','RA'];wds=['main','hold']
def calculate(allpoints,deck,links,tag=''):
 data=idx(allpoints,'case','short')
 for k in windows:
  a=data[k,'C'];data[k,'Current']=dict(a,bits=a['ref_bits'],source=a['source'],rate=a['ref_rate'],header=0)
 d1=[];d2=[];cache={};nm={t['short']:t for t in deck}
 def compare(u,v0,d,c):
  key=(u,v0,d,c)
  if key in cache:return cache[key]
  entries=cc.defaultdict(list);wins=ties=0
  for (k,),r in source0.items():
   if r['window']!=d or r['cfg']!=c:continue
   x,y=data[k,u],data[k,v0]
   assert x['source']==y['source']==r['source']and x['qp']==y['qp']
   q=dict(qp=int(r['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
   for lab0,pt in [('test',x),('anchor',y)]:
    q[lab0+'_rate_kbps']=float(pt['rate'])
    for z in 'yuv':
     assert pt[z]==x[z];q[lab0+'_psnr_'+z+'_db']=float(pt[z])
   entries[r['seq']].append(q);wins+=int(x['bits'])<int(y['bits']);ties+=x['bits']==y['bits']
  assert len(entries)==2
  bs=[];base=dict(trial=u,ref=v0,window=d,cfg=c)
  for seq0,p0 in sorted(entries.items()):
   assert sorted(t['qp']for t in p0)==[22,27,32,37]
   y=led.sequence_result(p0);assert y['status']=='complete' and not y['imputed_points']
   a=dict(**base,seq=seq0,**{f:y[f] for f in led.BD});bs.append(a);d2.append(a)
  a=dict(**base,**{f:stats.mean(x[f]for x in bs)for f in led.BD},wins=wins,ties=ties,seq1=bs[0]['seq'],seq2=bs[1]['seq'],first=bs[0]['bd_611_pct'],second=bs[1]['bd_611_pct'])
  cache[key]=a;d1.append(a);return a
 overview=[]
 for q in deck:
  name=q['short'];t=dict(q)
  for d in wds:
   for c in cfgs:
    pref=d+'_'+c;z=compare(name,'Current',d,c);a=compare(name,q['parent'],d,c)
    t[pref]=z['bd_611_pct'];t[pref+'_extra']=a['bd_611_pct'];t[pref+'_wins']=a['wins'];t[pref+'_ties']=a['ties']
    if q['role']=='posthoc':
     compare(name,('T9' if q['scope']=='0' else q['scope_name']+'-T9'),d,c)
    if q['scope']=='0':
     for ref0 in ('A','B'):compare(name,ref0,d,c)
    else:
     if q['role']=='integrate':compare(name,q['short'].split('-')[-1],d,c)
  overview.append(t)
 out=[]
 for fam in links:
  for d in wds:
   for c in cfgs:
    for role0 in ['A','B','C','AB','AC','BC','ABC']:
     h=fam[role0]
     if h=='Current':continue
     base0=fam['ABC']
     for a in role0:
      after=role0.replace(a,'');less=fam[after]if after else 'Current'
      if less==h:continue
      z=compare(h,less,d,c)
      out.append(dict(name=fam['name'],component=a,block=fam[a],alone=compare(fam[a],'Current',d,c)['bd_611_pct'],context=role0,**z))
    for a in ['A','B','C']:
     if fam[a]!='Current':compare('C',fam[a],d,c)
 for z in overview:
  if z['role']in ('replace','single'):
   for v0 in [u for u in deck if u['keys']==list0(fixed(z['keys'])&ci) and u['scope']=='0']:
    for d in wds:
     for c in cfgs:compare(z['short'],v0['short'],d,c)
 write(tables/(tag+'overview.csv'),overview);write(tables/(tag+'direct.csv'),d1);write(tables/(tag+'curves.csv'),d2);write(tables/(tag+'increments.csv'),out)
 for z in overview:
  if z['scope']=='0' and z['role']in ('original','replace','single','mapping','new'):
   print(z['short'],*[round(z[d+'_'+c+('_extra'if z['role']!='original'else'')],5)for d in wds for c in cfgs])
if __name__=='__main__':led.self_test();calculate(get('points'),plans,get('families_ablation'))
