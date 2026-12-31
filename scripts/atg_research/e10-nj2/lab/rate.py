from play import *
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
def cost():
 data=get('points')
 v=idx(data,'name','case');ar=cc.defaultdict(list)
 for k,t in tests.items():
  ar[t['window'],t['cfg'],t['seq']].append(k)
  v['Current',k]=dict(v['R-ALL',k],name='Current',bits=t['ref_bits'],header='0',rate=t['ref_rate'],digest=t['source'])
 gr={d:[seq for wd,cfg,seq in sorted(ar)if (wd,cfg)==d]for d in itertools.product(sets,cfgs)}
 summaries=[];curves=[];direct=[];cache={}
 def comp(u,ref,panel,cfg):
  u=aliases.get(u,u);ref=aliases.get(ref,ref)
  a0=u,ref,panel,cfg
  if a0 in cache:return cache[a0]
  ks=[k for s in gr[panel,cfg] for k in ar[panel,cfg,s]]
  if not all((k0,k)in v for k0 in (u,ref)for k in ks):return None
  assert len(ks)==8
  b=dict(trial=u,ref=ref,window=panel,cfg=cfg);q1=[]
  for title in gr[panel,cfg]:
   values=[];wins=ties=0
   for k in ar[panel,cfg,title]:
    a=v[u,k];b0=v[ref,k];r=dict(qp=int(a['qp']),status='measured',anchor_record_status='pass',test_record_status='pass')
    assert a['source']==b0['source']==tests[k]['source']
    for role,x in [('test',a),('anchor',b0)]:
     r[role+'_rate_kbps']=float(x['rate'])
     for z in 'yuv':
      assert x[z]==a[z];r[role+'_psnr_'+z+'_db']=float(x[z])
    values.append(r);wins+=int(a['bits'])<int(b0['bits']);ties+=a['bits']==b0['bits']
   assert sorted(t['qp']for t in values)==[22,27,32,37]
   t=led.sequence_result(values);assert t['status']=='complete'and not t['imputed_points']
   x=dict(**b,seq=title,wins=wins,ties=ties,**{k:t[k]for k in led.BD});q1.append(x);curves.append(x)
  x=dict(**b,**{k:stats.mean(y[k]for y in q1)for k in led.BD},wins=sum(y['wins']for y in q1),ties=sum(y['ties']for y in q1),seq1=q1[0]['seq'],seq2=q1[1]['seq'],first=q1[0]['bd_611_pct'],second=q1[1]['bd_611_pct'])
  direct.append(x);cache[a0]=x;return x
 def bd(a,b,p,c):
  v=comp(a,b,p,c);return v['bd_611_pct']if v else''
 def labelref(part):return 'R-ALL'if part.startswith('swap')else 'R-'+part
 def summarize(q):
  name=q['name'];part=q['part'];a=dict(q)
  for p0,c in itertools.product(sets,cfgs):
   x=comp(name,'Current',p0,c);y=comp(name,labelref(part),p0,c)
   if not x:continue
   rows0=[v[name,k]for seq in gr[p0,c]for k in ar[p0,c,seq]]
   total=lambda field:sum(int(z[field])for z in rows0)
   op=sum(total(z)for z in ('s','q','h','b'))
   n=sum(int(cat[k['case'],]['events'])for k in rows0)
   summaries.append(dict(name=name,ref=labelref(part),window=p0,cfg=c,mode=q['id'],role=q['role'],tables=q['tables'],weight_B=q['weight_B'],y=x['bd_y_pct'],u=x['bd_u_pct'],v=x['bd_v_pct'],bd=x['bd_611_pct'],increment=y['bd_611_pct']if y else'',wins=y['wins']if y else'',ties=y['ties']if y else'',events=n,reads=op,avg_per_n1=op/n,avg_per_regular=op/sum(int(tests[k['case']]['regular'])for k in rows0),peak=max(int(r['peak'])for r in rows0),changed=total('changed_C')))
 for row in modes:summarize(row)
 inc=[];overview=[]
 for row in get('candidates'):
  code=row['label'];u=code+'-ALL';o=dict(row);o['family']=code
  for p0,c in itertools.product(sets,cfgs):
   k=p0+'_'+c;o[k]=bd(u,'Current',p0,c);o[k+'_delta']=bd(u,'R-ALL',p0,c)
   for ref in ('H','Pr','M30','M34','Private','Equal','Mask','Solo','Pooled','C0','Focus','Rear','PrM'):
    for part in (['ALL','minus1','1','2','3','4']if ref in ('H','Pr','M30','Private','Equal','Mask','Focus','Rear','M34','PrM')else ['ALL','minus1']):
     if code+'-'+part in aliases and ref+'-'+part in aliases:bd(code+'-'+part,ref+'-'+part,p0,c)
   for suf in ['Six','Full']:
    for ref in ['H','Pr']:bd(code+'-'+suf,ref+'-'+suf,p0,c)
   for j in range(1,5):
    pure=code+'-'+str(j);less=code+'-minus'+str(j);swap=code+'-swap'+str(j)
    x=bd(pure,'Current',p0,c)
    if x=='':continue
    r=tab[aliases[pure],]
    inc.append(dict(family=code,window=p0,cfg=c,task=j,syntax=roles[j-1],solo=aliases[pure],mode=r['id'],n=r['tables'],bytes=r['weight_B'],alone=x,vs_old=bd(pure,'R-'+str(j),p0,c),joint=u,less=aliases[less],last=bd(u,less,p0,c),drop=bd(less,u,p0,c),swap=aliases.get(swap,''),in_original=bd(swap,'R-ALL',p0,c) if swap in aliases else ''))
  overview.append(o)
 write(tables/'summary.csv',summaries);write(tables/'direct.csv',direct);write(tables/'curves.csv',curves);write(tables/'parts.csv',inc);write(tables/'overview.csv',overview)
 print('pairs',len(direct),len(curves))
 for q in overview:print(q['family'],q['tables'],*[round(q[f'{s}_{c}{v}'],5)for s in sets for c in cfgs for v in (['','_delta']if s=='main'else['_delta'])])
if __name__=='__main__':led.self_test();cost()
