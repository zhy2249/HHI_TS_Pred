from evaluate import *
def focused(g,pin):
 # A smaller map between the full and Light footprints, and a history-augmented diagnostic.
 b=bits[g]
 sizes=[(8,5)if g==2 else(14,14),(6,5)if g==2 else(10,10)]
 rules=[('Compact',*sizes[0],2,'fast',65 if g==2 else 130,b,int(g==3)),('Edge',*sizes[1],2,'fast',50 if g==2 else 110,b,int(g==3)),('Trail',budgets[g],short[g],2,'full',80 if g==2 else 130,b,int(g==3))]
 devs=get(f'dev{g}');orig=[q for q in devs if q['variant']not in {t[0]for t in rules}]
 work=[]
 for label,*args in rules:
  x=train(g,label,'design',*args,'greedy',pin,2,5 if g==2 else 3);work.append(x)
  orig.append(train(g,label,'dev',*args,x['name'],pin))
 write(tables/f'dev{g}.csv',orig)
 write(tables/f'focused{g}.csv',work)
 evaluate(g,'dev')
def freeze():
 records=[];chosen={};roster=[]
 for g in groups:
  dev=get(f'dev{g}_summary');ready=[x for x in dev if int(x['trail'])==0]
  signed=[x for x in ready if x['variant']in ('Joint','Fine','Smooth','Balance','Rare','Position','Grouped','Compact','Light','Edge','Tiny','Precision')]
  key0=lambda a:float(a['score'])
  small=[x for x in signed if int(x['n'])<=(8 if g==2 else 14)and int(x['cap'])<=(5 if g==2 else 14)]
  best=min(signed,key=key0)['variant'];compact=min(small,key=key0)['variant']
  mapping={'S':best,'K':compact,'L':'Light','T':'Tiny','J':'Joint','G':'Grouped','P':'Precision','A':'Common','V':'Positive','O':'Original','D':'Redirect','U':'Private','B':'Legacy','H':'Trail'}
  chosen[g]=mapping
  for k,v in mapping.items():records.append(dict(f=g,tag=k,variant=v))
  for row in get(f'dev{g}'):
   if row['variant']in set(mapping.values()):roster.append(row)
  log('locked',axis[g],mapping)
 write(tables/'choices.csv',records);write(tables/'locked.csv',roster)
 for k in ['summary','tasks']:write(tables/('dev_'+k+'.csv'),get('dev2_'+k)+get('dev3_'+k))
 write(tables/'design.csv',get('screen')+get('focused2')+get('focused3'))
 write(tables/'development.csv',get('dev2')+get('dev3'))
 lockfile=meta/'lock.json';new=dict(selection=sha(tables/'choices.csv'),fit=sha(tables/'locked.csv'),dictionary=sha(tables/'dictionary.csv'),screen=sha(tables/'dev_summary.csv'),dev=sha(tables/'development.csv'),inputs=sha(tables/'inputs.csv'),observer=sha(obs))
 if lockfile.exists():assert new==rd(lockfile)
 else:put(lockfile,new)
 return chosen,roster
def final(g,pin,mapping,allrows):
 variants={x['variant']:x for x in allrows if int(x['f'])==g}
 out=[]
 for name in dict.fromkeys(mapping.values()):
  t=variants[name]
  n,cap,wb,bal,lam=map(int,[t['n'],t['cap'],t['wb'],t['balance'],t['smooth']])
  a=train(g,name,'final',n,cap,int(t['policy']),t['field'],lam,wb,bal,t['seed'],pin)
  out.append(a)
  if name!=mapping['S']:continue
  z=model(a['name'])[3]
  for tag in ['Lock','Abs','Sign','Gate','Equal','Alone']:
   kept=[]
   for j,x in enumerate(z):
    rr=x.copy()
    rr[1:5]=[dict(Lock=v,Abs=abs(v),Sign=int(v>0)-int(v<0),Gate=int(v!=0),Equal=1,Alone=int(k==j%4))[tag] for k,v in enumerate(x[1:5])]
    kept.append(rr)
   mode=f'{axis[g]}_control_{tag}'
   put(models/mode,f'{g} {cap} {wb} {n}\n'+''.join(' '.join(map(str,r))+'\n' for r in kept))
   h=train(g,tag,'final',n,cap,-1,t['field'],lam,wb,bal,mode,pin)
   assert [v[:5]for v in model(h['name'])[3]]==[v[:5]for v in kept]
   out.append(h)
 write(tables/f'final{g}.csv',out);return out
def run0():
 with cf.ThreadPoolExecutor(2)as pool:
  a=pool.submit(focused,2,0);b=pool.submit(focused,3,4);a.result();b.result()
  chosen,roster=freeze()
  a=pool.submit(final,2,0,chosen[2],roster);b=pool.submit(final,3,4,chosen[3],roster)
  write(tables/'final.csv',a.result()+b.result())
if __name__=='__main__':run0()
