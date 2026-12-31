from compact15 import *
def evalgroup(key,vals):
 assert len(vals)==len({r['tag']for r in vals})
 file='combo_'+key;dest=tb15/(file+'.csv');exe=work15/'combo15'
 if not dest.exists():subprocess.run([exe,file,key+'_0',*[v['tag']for v in vals]],check=True)
 existing=tab15(file);assert len(existing)==25*len(vals)
 assert {v['tag']for v in vals}==set(v['tag']for v in existing)
 old={(x['i'],x['parent']):x for x in tab15('first')if x['mode']=='orig'}
 p=[]
 for r in existing:
  i=r['i'];v=co[i];s=old[i,'PrismS'];h=old[i,'PrismH']
  k=dict(next(x for x in vals if x['tag']==r['tag']));k['obj']=k.pop('loss');w=100./int(v['bits'])
  assert v['part']=='select'
  p.append(dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],**k,parent=w*(float(r['base'])-float(s['bits'])),save=w*(float(r['base'])-float(r['bits'])),loss=w*(float(r['bits'])-float(s['bits'])),vsH=w*(float(r['bits'])-float(h['bits'])),ep=w*(float(r['ep'])-float(s['ep']))))
 return p
def aggregate(keys,tag):
 p=[]
 for k in keys:
  rows=evalgroup(k,tab15('all_'+k));p+=rows
  vals=report(rows,['loss'],['tag'])
  for t,a in by(vals,lambda v:v['tag']).items():print(t,*[round(x['loss'],6)for x in a],flush=True)
 save15(tag+'_points',p)
 info=['tag','model','key','k','ridge','tied','bits','width','bytes']
 for s,r in [('clips',info+['seq']),('avg',info)]:save15(tag+'_'+s,report(p,['parent','save','loss','vsH','ep'],r))
if __name__=='__main__':aggregate(sys.argv[2:],sys.argv[1])
