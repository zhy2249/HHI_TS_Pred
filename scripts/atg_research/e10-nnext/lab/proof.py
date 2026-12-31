from aggregate import *
def registry():
 tag=[]
 for t in tasks:
  ys=[]
  for row in groupn('modes'):
   if int(row['task'])!=t:continue
   id0=row['number'];m=int(row['mask'])
   r=refname(t,m)
   title=branchname(t,m)
   if m==63:title=tasks[t]+'全开'
   z='来源' if m<64 else '语法'
   ys.append(dict(id=id0,role={'全':'完全实验','对':'对照实验'}.get(row['kind'],'子实验'),part=z,model=row['active'],scope=title,full=labels[full(t)],ref=labels[r],run=row['name'],mode=row['mode'],SPS='0x%04X'%int(row['identity'])))
  tag+=sorted(ys,key=lambda v:('全单合减对'.index(v['id'][3]),v['id']))
 assert len(tag)==len(set(q['id'] for q in tag))==288
 write(tables/'catalog.csv',tag)
def main():
 led.self_test();registry()
 srcs=[(q['name'],q)for q in modes]
 data=groupn('points');anchor=load('base');lookup=uniq(data+anchor,'method','case')
 assert len(data)==4608 and len(anchor)==80
 pts=[];allcurves=[];direct=[];qt=[];check=[];stamps=[]
 # Verify identities and raw rates independently of the paired arithmetic wrapper.
 for k,src in cat.items():
  assert sha(base(k))==src['source']
  for t in tasks:
   st=rd(root/'work'/('N'+str(t))/k/'done.json');assert st['status']==0 and st['match']=='full'and st['reference']==src['source']
   assert st['inverse']==(78 if t==5 else 70)
   assert st['code']==sha(meta/('N'+str(t)+'.par'))and st['prog']==sha(root/'bin/replay3')
   stamps.append(dict(case=k,task=t,**st))
  for m in labels:
   v=lookup[m,k];ref=lookup['Current',k]
   f=base(k) if m=='Current' else baseline(int(v['task']),k) if m.startswith('R0')else root/'streams'/m/(k+'.bin')
   assert int(v['ref_bits'])==int(ref['bits'])and sha(f)==v['digest'] and int(v['bits'])==count(f.read_bytes()) and v['source']==ref['digest']
   assert float(v['rate'])==int(v['bits'])*int(src['fps'])/1000/int(src['frames'])
   assert all(float(v[ch])==float(src[ch])for ch in 'yuv')
   if m in mode:
    assert int(v['code'],16)==int(mode[m]['identity'])
   pts.append(dict(id=labels[m],source_table='ER1'if m.startswith('R0')else'Current'if m=='Current'else 'NL1',**v))
 write(tables/'points.csv',pts);write(tables/'integer_audit.csv',stamps)
 # Recheck all registered direct curves, without reconstructing from mean gains.
 curves=uniq([q for q in groupn('curves')if q['method']in mode],'method','ref','cfg','title')
 gap=0.
 for (u,v,c),m in summ.items():
  yv=[];nf=[]
  for title in ('BQMall','Johnny'):
   ks=sorted((k for k,s in cat.items()if s['config']==c and s['sequence']==title),key=lambda x:int(cat[x]['qp']))
   assert [int(cat[k]['qp'])for k in ks]==[22,27,32,37]
   normal=[];raw=[]
   for k in ks:
    a,b=lookup[u,k],lookup[v,k];pt=dict(qp=int(a['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
    for z,d in [('test',a),('anchor',b)]:
     pt[z+'_rate_kbps']=float(d['rate'])
     for ch in 'yuv':pt[z+'_psnr_'+ch+'_db']=float(d[ch])
    normal.append(pt)
    pr=pt.copy()
    for z,d in [('test',a),('anchor',b)]:
     pr[z+'_rate_kbps']*=1-int(d['header'])/int(d['bits'])
    raw.append(pr)
   res=led.sequence_result(normal)
   assert res['status']=='complete'and not res['imputed_points']
   av={ch:res[ch]for ch in metrics};yv.append(av)
   if u in mode:
    z=curves[u,v,c,title];gap=max(gap,max(abs(av[ch]-float(z[ch]))for ch in metrics))
   if v in ['Current',parent(int(mode[u]['task'])) if u in mode else '']:
    allcurves.append(dict(id=labels[u],ref=labels[v],cfg=c,title=title,**av))
   if v=='Current':
    h=led.sequence_result(raw);assert h['status']=='complete';nf.append(h[metrics[-1]])
  gap=max(gap,max(abs(stats.mean(t[ch]for t in yv)-float(m[ch]))for ch in metrics))
  direct.append(dict(id=labels[u],base=labels[v],no_header=stats.mean(nf)if nf else'',**m))
 assert gap<1e-6
 write(tables/'curves.csv',allcurves);write(tables/'direct.csv',direct)
 controls=[]
 for name in ['pre','D','U6','U5','V6','V5','W5','Z5','Y5','J5','P5']:
  for a in load(name+'_summary'):
   if not a['method'].startswith('R0'):controls.append(dict(batch=name,**a))
 write(tables/'iterations.csv',controls)
 # Original training streams and original observer receipts are read only.
 tr=load('roles')
 trial=[]
 for k,t in bvi.items():
  assert sha(t['file'])==t['sha256']
  assert not any(a in t['seq']for a in ('BQMall','Johnny'))
  marker=rd(E/'data'/k/'ok.json');assert marker['source']==t['sha256']
  assert marker['frames']==t['frames']or int(marker['frames'])==int(t['frames'])
  assert len(t['md5'])==int(t['frames'])
  trial.append(dict(case=k,config=t['config'],name=t['seq'],role=marker['role'],frames=t['frames'],qp=t['qp'],source=t['sha256'],rec=marker['bin']))
 assert len(trial)==137 and len({q['name']for q in trial})==29
 write(tables/'training.csv',trial)
 folds=[];freeze=rd(meta/'frozen.json')
 for j in keys:
  f=load(f'fold{j}');m0=rd(models/f'ab{j}.done')
  assert sha(models/f'ab{j}.wts')==m0['data'] and sha(models/f'ab{j}.inp')==m0['input']
  h=freeze[str(task[j])];entry=getbase(task[j])[j]
  folds.append(dict(task=task[j],head=j,name=f[0]['target'],events=sum(int(q['events'])for q in f),sample=sum(int(q['sample'])for q in f),subsample=131072,tables=len(entry['tables']),source=h['src'],teacher=sha(E/'study'/str(j)/'R2.json'),model=m0['input'],reduced=m0['data']))
 write(tables/'heads.csv',folds)
 z0=dict(versions=len(modes),points=len(data),pairs=len(direct),mean_abs_max=gap,sequence_pairs=len(curves),observed=len(load('observed')),cases=len(cat),trained=len(trial),raw_equal=len(stamps),samples=sum(v['sample']for v in folds),total=sum(v['events']for v in folds),projected=len(folds)*131072)
 put(tables/'audit.json',z0);print(z0)
if __name__=='__main__':main()

