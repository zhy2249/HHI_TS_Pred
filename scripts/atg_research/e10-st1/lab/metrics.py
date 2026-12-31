from emit import *
from math import isclose
def read(n):return rows(tables/(n+'.csv'))
def by(rows0,*fields):return {tuple(r[f]for f in fields):r for r in rows0}
def total(arr,col):return sum(int(r[col])for r in arr)
def avg(tmp,col):return stats.mean(float(r[col])for r in tmp)
def bc(a):return (min(0,a),max(a,0))
def list_sets():
 cfgs=cc.defaultdict(list)
 for a in read('mean'):cfgs[a['method']].append(a['cfg'])
 info=rows(meta/'tools.csv')
 cmd=[];totalbanks=[];cuts=[]
 fs,caps,slots=fields()
 for h,f in variants():
  me=identity(h,f)
  banks=[];mx=0;mxcond=0;groups=[]
  if h<12:
   for g,bank in enumerate(model(h)):
    if not bank or not scope_ok(f,g):continue
    groups.append(str(g));banks+=bank
    mx=max(mx,len(bank));mxcond=max(mxcond,sum(len(c)for c,w in bank))
    assert len(bank)<=min(12,caps[g][1])
    for i,(cols,w)in enumerate(bank):
     assert fs[g][cols[0]][1]==h and all(fs[g][k][1]in (h,0)for k in cols)
     cuts.append(dict(method=me,family=g,syntax=names[g],table=i,short=int(i<caps[g][0]),depth=len(cols),cells=len(w),nonzero=sum(v!=0 for v in w),dictionary=' '.join(map(str,cols)),sources=' '.join(codes[fs[g][e][1]] for e in cols)))
  else:groups=[str(g)for g,pair in enumerate(slots)if max(pair)>=0]
  cmd.append(dict(method=me,scope=f,id=h,code=codes[h],name=info[h]['name'],configs='+'.join(cfgs[me]),sps='0x%04X'%tag(h,f),startup='E10-M1-ST1 id=%02d module=%s scope=%d run=%s'%(h,codes[h],f,me),families=' '.join(groups),tables=len(banks),operands=sum(len(c) for c,w in banks),cells_i8_B=sum(len(w) for c,w in banks),nonzero=sum(v!=0 for c,w in banks for v in w),peak_tables=mx,peak_tests=mxcond,family_B=1362,odds_B=388 if h!=12 else 0,routes_B=40 if h==12 else 0))
  assert len(banks)or h==12
 write(tables/'methods.csv',cmd);write(tables/'table_sizes.csv',cuts)
 return cmd
def measures():
 spec=by(list_sets(),'method')
 fam=read('family_points');account=read('account');frame=read('frames')
 dev=by([a for a in read('dev_rank')if a['selected']=='1'],'cfg','method')
 main=by(read('mean'),'cfg','method')
 pts=read('points')
 per=[];marg=[];tidx=[];usage=[]
 for (c,n),z in main.items():
  src=z['source'];f=int(z['scope'])
  x=[r for r in fam if r['cfg']==c and r['method']==n]
  a=[r for r in account if r['cfg']==c and r['method']==n]
  assert len(a)==8 and len(x)==160
  b=[r for r in pts if r['cfg']==c and r['method']==n]
  assert sum(1 for r in b if float(r['delta_pct'])<0)==int(z['won_points'])
  for r in x:
   if not scope_ok(f,int(r['family'])):assert float(r['local_bits'])==int(r['applied'])==int(r['reads'])==int(r['tests'])==0
  for r in a:
   assert isclose(float(r['local_price'])+float(r['externality'])+float(r['round_end_escape'])-float(r['head']),int(r['real_saved']),abs_tol=1.e-6)
  regular=total(x,'regular');act=total(x,'applied');tests=total(x,'tests');reads=total(x,'reads')
  m=spec[n,]
  assert reads<=m['peak_tables']*act and tests<=m['peak_tests']*act
  key={u:z[u]for u in ('cfg','method','source','scope')}
  per.append(dict(**key,regular=regular,applied=act,coverage_pct=100*act/regular,tests=tests,weights=reads,tests_per_bin=tests/regular,weights_per_bin=reads/regular,tests_per_active=tests/act if act else 0,weights_per_active=reads/act if act else 0,max_tests=m['peak_tests'],max_weights=m['peak_tables'],changed_rows=total(x,'row_changes'),changed_intervals=total(x,'act_changes'),active_families=len(set(r['family']for r in x if int(r['applied'])))))
  if f>=0:
   srcs=[r for r in fam if r['cfg']==c and r['method']==src and scope_ok(f,int(r['family']))]
   direct=sum(float(r['local_pct']) for r in srcs)/8
   assert abs(sum(float(r['local_pct']) for r in x)/8-direct)<1e-7
   old=dev[c,n];w=max(b,key=lambda t:float(t['delta_pct']))
   marg.append(dict(**key,dev_rank=old['rank'],dev_wins=old['positive'],dev_n=old['points'],dev_save_pct=old['avg'],val_local_pct=direct,val_save_pct=-avg(b,'delta_pct'),val_bd611_pct=z['bd_611_pct'],C=z['C_BQMall'],E=z['E_Johnny'],val_wins=z['won_points'],worst=w['case'],worst_rate_pct=w['delta_pct'],tables=m['tables'],weight_B=m['cells_i8_B']))
  for seq in ['BQMall','Johnny']:
   aa=[q for q in a if q['seq']==seq]
   ff=[q for q in frame if q['cfg']==c and q['method']==n and q['seq']==seq]
   vcf=sum(int(q['saving_vcl']) for q in ff);assert vcf==total(aa,'vcl_saved')
   refs={q['case']:int(q['ref_bits']) for q in aa}
   for kind in ('I','inter'):
    grp=[q for q in ff if (q['slice']=='I')==(kind=='I')]
    for tid in sorted(set(q['tid']for q in grp)):
     subset=[q for q in grp if q['tid']==tid]
     v=total(subset,'saving_vcl'); orig=total(subset,'ref_vcl')
     tidx.append(dict(**key,seq=seq,slice=kind,tid=tid,frames=len(subset),reference_vcl=orig,savings=v,within_pct=100*v/orig,of_total_pct=sum(25*int(q['saving_vcl'])/refs[q['case']] for q in subset)))
   def amt(col):return stats.mean(100*float(q[col])/int(q['ref_bits'])for q in aa)
   iu=sum(25*int(q['saving_vcl'])/refs[q['case']] for q in ff if q['slice']=='I')
   usage.append(dict(**key,seq=seq,local_pct=amt('local_price'),carry_pct=amt('externality'),end_pct=amt('round_end_escape'),head_pct=amt('head'),I_pct=iu,inter_pct=amt('vcl_saved')-iu,actual_pct=amt('real_saved')))
 write(tables/'work.csv',per);write(tables/'shortlist.csv',marg);write(tables/'by_tid.csv',tidx);write(tables/'reconcile.csv',usage)
def access():
 raw=read('audit')
 assert len(raw)==288
 per=read('work');out=[]
 for r in per:
  c,n=r['cfg'],r['method']
  s=[q for q in raw if q['cfg']==c and q['method']==n]
  assert len(s)==8
  k=int(r['regular'])/1000
  calls=lambda key:total(s,key)/k
  out.append(dict(cfg=c,method=n,bins=int(k*1000+.5),nodes=total(s,'nodes'),edge_segments_k=calls('contacts'),freq_k=calls('bands'),ref_pixel_k=calls('sample_operands')+calls('moved_samples'),moved_pixel_k=calls('moved_samples'),motion_k=calls('motion_entries'),label_k=calls('label_entries'),label_cu_writes_k=calls('label_CU_writes'),state_B=s[0]['state_B'],map_header_B=s[0]['map_metadata_B']))
  if int(r['scope'])>=0:
   cur=[q for q in raw if q['cfg']==c and q['method']==r['source']]
   assert sorted([dict(q,method='')for q in s],key=lambda q:q['case'])==sorted([dict(q,method='')for q in cur],key=lambda q:q['case'])
 write(tables/'access.csv',out)
def sizes():
 apps=['Current','off','clean-H']+[r['method'] for r in read('methods')]
 tab=[]
 for n in apps:
  f=root/'bin'/n/'DecoderApp'
  data=subprocess.check_output(['size','-A',str(f)],text=True)
  met={y.split()[0]:int(y.split()[1])for y in data.splitlines()if y.strip().startswith('.')}
  text=met['.text'];ro=met['.rodata']
  if n=='Current':t,r=text,ro
  tab.append(dict(method=n,enc=sha(f.parent/'EncoderApp'),dec=sha(f),text_B=text,rodata_B=ro,dtext=text-t,drodata=ro-r,decoder_B=f.stat().st_size))
 write(tables/'builds.csv',tab)
if __name__=='__main__':
 measures()
 if 'size'in sys.argv:sizes()
 if 'access'in sys.argv:access()
