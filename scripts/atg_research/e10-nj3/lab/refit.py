from estimate import *
def pick():
 methods=[];selected={};records=[]
 for g in priority:
  d=get('dev%d_summary'%g);v=get('dev%d'%g)
  for y in v:
   if 'Private' in y['variant']:assert int(y['policy'])==-1
  regular=[x for x in d if x['variant'] not in ['Private','Equal','Mask','WPrivate','WEqual','WMask','Fixed']]
  opt=lambda l:min(l,key=lambda x:float(x['score']))['variant']
  nohis=[x for x in regular if x['trail']=='0']
  same=[x for x in nohis if (g==6 or int(x['cap'])<=short[g]) and (g!=6 or (int(x['active'].split()[0])<=26 and max(map(int,x['active'].split()[1:]))<=22))]
  ranks={'lead':opt(nohis),'peak':opt(regular),'matched':opt(same),'light':'Light','natural':'M','fixed':'Fixed','common':'Equal','gate':'Mask','alone':'Private'}
  selected[g]=ranks
  records.extend(dict(f=g,scene=k,rule=u)for k,u in ranks.items())
  variants=set(ranks.values())|{'Rare','Hist'}
  if g in (4,5):variants.update(['Plain','Wide','W4','Pack','WMask','WPrivate','WEqual','Rich','Half','Six','Free','LowPenalty'])
  if g==6:variants.update(['Big','Small','Bound','Limit','History','Max'])
  if g in (2,3):variants.update(['Smooth','Free'])
  for q in v:
   if q['variant'] in variants:methods.append(q)
  log('decision',g,ranks)
 write(tables/'locked.csv',records);write(tables/'chosen.csv',methods)
 write(tables/'dev_training.csv',sum([get(f'dev{g}')for g in priority],[]))
 write(tables/'develop.csv',sum([get(f'dev{g}_summary')for g in priority],[]))
 lock=dict(choices=sha(tables/'locked.csv'),policy=sha(tables/'chosen.csv'),bvi=sha(tables/'bvi.csv'),inputs=sha(tables/'addresses.csv'),before='first native integer test',dev='0.35*(LB+RA)+0.30*max(LB,RA)')
 put(meta/'decision.json',lock)
 return selected,methods
def refit():
 selected,methods=pick()
 def fitone(q,pin):
  return fit(int(q['f']),q['variant'],int(q['n']),int(q['cap']),int(q['policy']),q['field'],float(q['smooth']),int(q['balance']),int(q['bits']),'final',1,6,q['seed'],pin)
 def extras(g,c,pin):
  result=[];d=idx(get(f'dev{g}'),'variant')
  for label in sorted({selected[g]['lead'],selected[g]['peak']}):
   if label in ('Wide','M'):continue
   q=d[label,]
   for nm,pol in [('Eq',0),('Gate',1),('Alone',-1)]:
    z=dict(q,variant=label+nm,policy=pol,seed=f'N{g}_disjoint'if pol==-1 else q['seed'])
    assert int(z['n'])<=int((models/z['seed']).read_text().split()[3])
    result.append(fitone(z,pin))
  return result
 def worker(seq,pin):
  out=[]
  for g in seq:
   items=[q for q in methods if q['f']==str(g)]
   rank=['M','Wide',selected[g]['lead'],selected[g]['matched'],selected[g]['peak'],'Fixed','Equal','Private','Mask','WEqual','WPrivate','WMask']
   items.sort(key=lambda q:rank.index(q['variant']) if q['variant']in rank else 100)
   a=[fitone(q,pin)for q in items]
   if g==5:a.extend(extras(g,selected,pin))
   write(tables/f'final{g}.csv',a);out+=a
  return out
 with cf.ThreadPoolExecutor(2)as pool:
  a=pool.submit(worker,[5,2,3],0)
  b=pool.submit(worker,[4,6],4);out=a.result()+b.result()
 write(tables/'final_training.csv',out)
if __name__=='__main__':refit()
