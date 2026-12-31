from query import *
number={name(i):str(i)for i in range(51)}
def org(z):
 group={};pts={};titles=cc.defaultdict(list)
 for t in read(z+'curves'):
  if t['candidate'] not in number:continue
  titles[t['cfg'],t['candidate'],t['reference']].append([t['title'],float(t['bd_611_pct'])])
 for t in ss[z].values():
  i=number.get(t['candidate'])
  if i is None:continue
  j=number.get(t['reference'],t['reference'])
  x=dict(val=float(t['bd_611_pct']),w=int(t['wins']),title=titles[t['cfg'],t['candidate'],t['reference']],**{k:float(t[f'bd_{k}_pct'])for k in 'yuv'})
  assert len(x['title'])==2
  group.setdefault(i,{}).setdefault(j,{})[t['cfg']]=x
 for t in read(z+'points')+([]if z else read('prior')):
  i=number.get(t['method'],t['method'])
  pts.setdefault(i,{})[t['case']]={k:t[k] for k in ('cfg','seq','start','qp','bits')}
 return dict(s=group,p=pts)
times0={}
for (c,i),v in cpus.items():times0.setdefault(i,{})[c]=v
bundle=dict(sets=[org(z)for z in ss],models={t['mode']:t for t in read('models')},times=times0)
s=(report/'head.tpl').read_text()+(report/'body.tpl').read_text().replace('__DATA__',json.dumps(bundle,ensure_ascii=False,separators=(',',':')))
put(out/'N1-V5.html',s);print(len(s))
