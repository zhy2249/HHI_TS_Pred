from reprice import *
def main():
 samples=rows(tables/'replay.csv')
 allpoints=[];summary=[];phase=[];account=[];prnt=[]
 for k,t in cases.items():
  if t['role']!='test':continue
  folder=root/'replay/test'/k
  ref=Path(t['file']).read_bytes();n=int(t['frames'])
  types=re.findall(r'^POC\s+(\d+) .*?TId:\s*(\d+).*?,\s*([IBP])-SLICE',Path(t['log']).read_text(),re.M)
  assert len(types)==n
  old={(int(r['module']),int(r['target']),int(r['family'])):r for r in rows(folder/'family.csv')}
  with TemporaryDirectory(dir=folder)as td:
   tmp=Path(td)
   for h,f in combos(t['config']):(tmp/f'{h}_{f}').mkdir()
   run([root/'bin/attribution',root/'traces'/k/'events.dat',tmp,root/'models',folder/'plan.txt',folder/'attrib.csv'],folder,'attrib')
   index=cc.defaultdict(list)
   for entry in rows(folder/'attrib.csv'):index[int(entry['module']),int(entry['scope']),int(entry['family'])].append(entry)
   for s in [a for a in samples if a['case']==k]:
    h=int(s['group']);f=int(s['scope']);name=s['method']
    obj,vec=rewrite(ref,tmp/'0_-1',tmp/f'{h}_{f}',n)
    assert sum(vec)==int(s['vcl_save']) and signal(obj,tag(h,f))==(folder/(name+'.bin')).read_bytes()
    total=float(s['ref_bits']);cost=0;lc=0;offset=0;reads=0
    header=dict(cfg=t['config'],seq=t['seq'],case=k,qp=t['qp'],method=name,scope=f)
    for g in range(20):
     z=index[h,f,g]; assert len(z)==n
     actual=sum(float(y['price_bits'])for y in z);local=sum(float(y['local_bits'])for y in z)
     assert abs(actual-float(old[h,f,g]['price_bits']))<1.e-7
     cost+=actual;lc+=local
     xx={q:sum(int(y[q])for y in z)for q in ['regular','applied','row_changes','act_changes','reads','tests']}
     assert xx['reads']==int(old[h,f,g]['table_reads'])and xx['act_changes']==int(old[h,f,g]['changed_at_ref_width'])
     if not xx['applied']:assert local==0
     reads+=xx['reads']
     isave=sum(float(y['local_bits']) for y in z if types[int(y['frame'])][2]=='I')
     allpoints.append(dict(**header,family=g,syntax=names[g],**xx,ref_bits=int(total),price_bits=actual,local_bits=local,price_pct=100*actual/total,local_pct=100*local/total,I_pct=100*isave/total,inter_pct=100*(local-isave)/total))
    assert reads==int(s['table_reads'])
    account.append(dict(**header,bits=s['bits'],ref_bits=s['ref_bits'],head=s['signal'],vcl_saved=int(s['vcl_save']),real_saved=int(total)-int(s['bits']),full_price=cost,local_price=lc,externality=cost-lc,round_end_escape=int(s['vcl_save'])-cost))
    for tx in sorted(set((a,b)for _,a,b in types)):
     ii=[i for i,(_,a,b)in enumerate(types)if(a,b)==tx]
     phase.append(dict(**header,kind=tx[1],tid=tx[0],images=len(ii),vcl_save_bits=sum(vec[i]for i in ii),ref_bits=int(total)))
  log('independent accounting',k)
 for cfg in ['LB','RA']:
  for m0 in codes[1:]:
   zlist=[]
   for g in range(20):
    x=[q for q in allpoints if q['cfg']==cfg and q['method']==m0 and q['family']==g];assert len(x)==8
    avg=lambda u:stats.mean(q[u]for q in x)
    s={h:sum(v[h]for v in x)for h in ['regular','applied','row_changes','act_changes','reads','tests']}
    zlist.append(dict(cfg=cfg,method=m0,family=g,syntax=names[g],**s,local_pct=avg('local_pct'),price_pct=avg('price_pct'),I_pct=avg('I_pct'),inter_pct=avg('inter_pct'),positive=sum(u['local_pct']>0 for u in x),BQMall=stats.mean(q['local_pct']for q in x if q['seq']=='BQMall'),Johnny=stats.mean(q['local_pct']for q in x if q['seq']=='Johnny'),bits_per_kbin=1000*sum(q['local_bits']for q in x)/s['regular']if s['regular']else 0))
   zz=sorted(zlist,key=lambda x:-x['local_pct']);summary+=zz
   log(cfg,m0,[(a['family'],round(a['local_pct'],4))for a in zz[:3]])
 assert len(allpoints)==5760 and len(summary)==480
 for v,series in [('family_points',allpoints),('families',summary),('account',account),('frame_class',phase)]:write(tables/(v+'.csv'),series)
if __name__=='__main__':main()
