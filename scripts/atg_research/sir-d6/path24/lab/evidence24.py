from twentyfour import *
def check(save=True):
 base={(v['cid'],v['label']):v for v in tab24('ctc')}
 profiles=tab24('ready');negative=tab24('ready_negative')
 assert len(profiles)==len(set((q['cid'],q['label'])for q in profiles))==176
 assert len(negative)==60 and all(v['code']!='0'and v['frames']=='0'for v in negative)
 keys=json.loads((pub24/'readers.json').read_text())
 for p0,h in keys['files'].items():assert sha(root/p0)==h
 assert sum(int(v['checked'])for v in profiles)==5696
 for x in profiles:
  u=base[x['cid'],x['label']]
  assert x['app']==keys['apps'][x['label']]and u['decoder']!=x['app']and x['stream']==u['stream']
  assert (x['start'],x['qp'],x['cfg'],x['seq'],x['checked'])==(u['start'],u['qp'],u['cfg'],u['seq'],u['checked'])
 u=tab24('rom')
 for q in tab24('cards'):
  v,w=[next(r for r in u if r['label']==q['name']and r['edition']==k) for k in ('R1','R2')]
  assert int(v['fixed'])-388==int(w['fixed'])==int(q['fixed'])
  assert v['legacy']=='388' and w['legacy']=='0' and w['main']=='196'
  assert keys['apps'][q['name']]==w['app']
 x=tab24('division');assert sum(int(v['rem0'])for v in x)==0
 assert len(tab24('exact_native'))==112
 assert sum(int(v['frames'])for v in tab24('exact_native'))==2744
 items=[]
 for n in ['Axis24','Band24','Fold24','Joint24']:
  lines=by([v for v in tab24('bvi_points')if v['label']==n],lambda r:r['seq'])
  for k,z in lines.items():
   for cfg,a in by(z,lambda r:r['cfg']).items():
    items.append(dict(seq=k,label=n,cfg=cfg,n=len(a),delta=mean(float(v['vs23'])for v in a),cost=mean(float(v['fee'])for v in a),wins=sum(float(r['vs23'])>0 for r in a)))
 out=tab24('probe_summary')
 a=tab24('packed');pts=[]
 for n in ('LB','RA','all'):
  r=[q for q in a if q['label']=='Axis24'and n in ('all',co[q['i']]['cfg'])]
  counts=lambda k:sum(int(x[k])for x in r)
  pts.append(dict(cfg=n,points=len(r),events=counts('n'),total=counts('stages'),first=counts('paths'),avoided=counts('stages')-counts('paths'),fraction=100*(1-counts('paths')/counts('stages'))))
 for k,z in [('bvi_clips',items),('path_counts',pts)]:
  if save:save24(k,z)
  else:assert tab24(k)==[{j:str(v)for j,v in x.items()}for x in z]
def sections():
 s=[]
 for c in tab24('rom'):
  tag=c['label'];v=work24/('ready' if c['edition']=='R2'else '')/tag;f=v/('Read'+tag);assert sha(f)==c['app']
  a=subprocess.check_output(['size','-A',f],text=True)
  data={t.split()[0]:int(t.split()[1])for t in a.splitlines()if t.startswith('.')}
  cmd=subprocess.check_output(['size',v/'compute.o'],text=True).splitlines()[1].split()
  s.append(dict(**c,file=f.stat().st_size,text=data['.text'],ro=data['.rodata'],bss=data['.bss'],objectText=cmd[0],objectData=cmd[1],objectBss=cmd[2]))
 save24('compared',s)
if __name__=='__main__':check();sections()
