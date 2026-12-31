from proj import *
def generate():
 z=take('final_check_points')
 vals=[]
 for name,key,sc in [('R38','Profile8','3'),('R10','Profile4','2')]:
  for u in z:
   if (u['key'],u['scope'])==(key,sc):vals.append(dict(name=name,**u))
 assert len(vals)==70
 export('bvi_fixed',vals)
 hold=[]
 for v in take('final_check_rollup'):
  k=v['key'];t0=v['scope']
  if t0=='0' or (k=='Base8' and t0=='1'):continue
  matched=[u for u in z if (u['key'],u['scope'],u['cfg'])==(k,t0,v['cfg'])]
  assert len(matched)==int(v['n'])
  v['effect']={'1':'仅改变历史写入','2':'10 组校准','3':'38 组校准'}[t0]
  v['wins']=sum(float(u['gain'])>1e-8 for u in matched)
  hold.append(v)
 export('holdout',hold)
 arr=[]
 for n,file,groups,rom in [('Flux8',root/'path2/work/Flux_8.dat',0,0),('R38',wk/'Profile8.param',38,321),('R10',wk/'Profile4.param',10,359)]:
  sz=file.stat().st_size
  assert sz==(118776 if n=='Flux8'else (121848 if n=='R38'else 74616))
  arr.append(dict(label=n,params=sz,groups=groups,rom=rom,dim=16,state=32+28*groups,coefficient_file=sha(file)))
 export('memory',arr)
 # Compute per-task contributions only on BVI post-freeze sources.
 a=take('final_check');out=[]
 for (i,role),g in by(a,lambda r:(r['i'],r['role'])).items():
  b=co[i]
  def loss(k,h):
   x,=[v for v in g if v['model']==k and int(v['scope'])==h];return float(x['cost'])
  host=float(g[0]['host']);base=loss('Base8',0)
  sense=loss('Profile8',1);rule=loss('Base8',3);full=loss('Profile8',3)
  other=loss('Profile4',2)
  c=100/int(b['bits'])
  out.append(dict(i=i,role=role,seq=b['seq'],cfg=b['cfg'],n=g[0]['n'],vs567=(host-full)*c,write=(base-sense)*c,cal=(base-rule)*c,R38=(base-full)*c,inter=(sense+rule-base-full)*c,R10=(base-other)*c))
 assert len(out)==35*38
 for v in vals:
  assert abs(sum(w[v['name']] for w in out if v['i']==w['i'])-float(v['gain']))<1e-8
 export('bvi_credit',out)
 export('bvi_roles',report(out,['vs567','write','cal','R38','inter','R10'],['role']))
 for cfg in ['LB','RA']:
  u=[r for r in take('bvi_roles')if r['cfg']==cfg]
  print(cfg,[(z['role'],round(float(z['R38']),6))for z in sorted(u,key=lambda z:-float(z['R38']))[:8]],'inter',sum(float(z['inter'])for z in u))
if __name__=='__main__':generate()
