from analyse2 import *
names_cn=['是否划分','划分方式','跳过标志','合并标志','合并索引','高级合并','预测模式','运动相关','根 CBF','分量 CBF','末位置','系数组显著性','系数显著性','系数幅值','LFNST','变换工具','符号预测','变换跳过残差','滤波与控制','其余语法','全部语法']
source_cn=dict(H='跨语法历史',S='空间邻块结构',P='当前语法路径',F='邻块频域摘要')
def caption(g):return names_cn[int(g)]
def allfront():
 for cfg in ['LB','RA']:
  ar=[q for q in read('draft')if q['cfg']==cfg and q['scope']!='-1']
  print(cfg,'all mask',*(sum(1 for q in ar if float(q[b])<0)for b in ['solo_bd_611_pct','marg_bd_611_pct','solo_header_free611']))
  print('neg both',sum(1 for q in ar if max(float(q['solo_bd_611_pct']),float(q['marg_bd_611_pct']))<0))
  for m1 in ('solo_','marg_'):
   print(m1,'8/8',sum(int(q[m1+'wins'])==8 for q in ar), 'two film',sum(max(float(q[m1+t+'611'])for t in ['C','E'])<0 for q in ar))
  print('0+',sum(float(q['solo_bd_611_pct'])>=0 and float(q['marg_bd_611_pct'])<0 for q in ar))
 s=ix(read('draft'),'cfg','scope','source')
 for g in range(20):
  for i in 'HSPF':
   a,b=s['LB',str(g),i],s['RA',str(g),i]
   if all(int(t['solo_wins'])==8 and int(t['marg_wins'])==8 for t in (a,b)):print('32/32',i,g)
def explain():
 meta0=read('banks')
 defs=['Context','CurrentRow']
 for h in range(1,5):
  defs += ['token'+str(h),'contextPlus1_'+str(h),'valuePlus1_'+str(h),'familyPlus1_'+str(h),'matchAndValue_'+str(h),'contextGap_'+str(h)]
 defs+=['lastRaw','rawGap','last4Bits','tickWidth','families12','familyMatch1','familyMatch2','contextRepeat12']
 defs+=['leftLogW','leftLogH','aboveLogW','aboveLogH','leftCBF','aboveCBF']
 for n in ['pieces','half','offset','cover','skipRatio','quarter','supportRatio','thinRatio']:defs+=[n+'_L',n+'_A']
 defs+=['piecesSum','availableEdges']
 defs+='phase inter channel plane logW logH depth qtDepth btDepth split prevBranch legalMask chosenSplit mode skip merge affine tuDepth cbfMask qpTag predType sizeSum aspect countLegal phasePlane phaseSlice'.split()
 defs+='bandL bandA fillL fillA peaksL peaksA meanL meanA strongL strongA maxL maxA bandSum fillSum maxSum strongSum'.split()
 assert len(defs)==100
 res=[]
 for j,label0 in enumerate(defs):
  group='common' if j<2 else 'H'if j<34 else'S'if j<58 else'P'if j<84 else'F'
  hits=[q for q in meta0 if str(j) in q['ids'].split()]
  assert all(group=='common' or group in a['model'] for a in hits)
  res.append(dict(id=j,feature=label0,source=group,banks=len(hits),solo_families=' '.join(q['family']for q in hits if q['model']==group)))
 write(tables/'fields.csv',res)
 r=[]
 for name in ('Current','off','universal'):
  b=root/'bin'/name
  for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):
   f=b/app
   if not f.is_file():continue
   p=subprocess.check_output(['size','-A',str(f)],text=True)
   ss={a.split()[0]:int(a.split()[1])for a in p.splitlines()if a.strip().startswith('.')}
   r.append(dict(program=name,app=app,sha256=sha(f),text=ss['.text'],rodata=ss['.rodata'],file=f.stat().st_size))
 write(tables/'builds.csv',r)
def decompose():
 # Allocate the direct BD-rate vs Current as a cooperative game. Never replace a direct marginal with this auxiliary share.
 dirs=ix(read('direct'),'cfg','scope','model','reference')
 bg=read('backgrounds')
 out=[]
 for cfg in ('LB','RA'):
  for g in map(str,range(-1,20)):
   row0=dirs[cfg,g,'HSPF','Current']
   shares=[]
   for a in 'HSPF':
    subtotal=[]
    for b in bg:
     if (b['cfg'],b['scope'],b['source'])!=(cfg,g,a):continue
     t=dirs[cfg,g,b['joint'],'Current']
     c=dirs[cfg,g,b['base'],'Current'] if b['base']!='Current' else {'bd_611_pct':0}
     n=len(b['base']) if b['base']!='Current' else 0
     subtotal.append((float(t['bd_611_pct'])-float(c['bd_611_pct']))/(4*math.comb(3,n)))
    assert len(subtotal)==8
    shares.append(sum(subtotal))
   assert abs(sum(shares)-float(row0['bd_611_pct']))<1.e-8
   out.append(dict(cfg=cfg,scope=g,syntax=names[int(g)]if int(g)>=0 else 'all',**{s+'_share_pp':x for s,x in zip('HSPF',shares)},joint_bd611_pct=row0['bd_611_pct']))
 write(tables/'shares.csv',out)
def compact():
 old=ix(rows(root.parent/'e10-st1/tables/mean.csv'),'cfg','method')
 new=ix(read('direct'),'cfg','scope','model','reference')
 v=[]
 for cfg in ('LB','RA'):
  for n in 'HSPF':
   x=old[cfg,n];y=new[cfg,'-1',n,'Current']
   v.append(dict(cfg=cfg,source=n,ST1_611=x['bd_611_pct'],ST2_611=y['bd_611_pct'],gap_pp=float(y['bd_611_pct'])-float(x['bd_611_pct']),ST1_C=x['C_BQMall'],ST2_C=y['C611'],ST1_E=x['E_Johnny'],ST2_E=y['E611']))
 write(tables/'vs_ST1.csv',v)
 src=rows(root.parent/'e10-st1/tables/points.csv')
 assert all(caseindex[x['case']]['source']==x['reference'] for x in src)
 ranges=[]
 for m0 in range(1,16):
  for g in range(-1,20):
   ranges.append(dict(method=label(m0,g),mask=m0,sources=codes[m0],scope=g,syntax=caption(g),identity=to_id(m0,g),native='paired' if m0 in prim else 'supplement' if g<0 else 'inverse only',LB='BQMall-64-32 Johnny-64-32',RA='BQMall-256-33 Johnny-64-33',qps='22 27 32 37'))
 write(tables/'experiments.csv',ranges)
if __name__=='__main__':
 allfront();explain();decompose();compact()
