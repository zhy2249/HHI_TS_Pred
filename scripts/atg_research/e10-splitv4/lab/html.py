from query import *
def generate():
 ids={prof(i):str(i) for i in modes}
 clock=ix(read('clock_points'),'case','method') if live else {}
 points=cc.defaultdict(dict);pairs=cc.defaultdict(lambda:cc.defaultdict(dict))
 for v in read('points')+read('history'):
  name0=v['method'];k=v['case'];t=clock.get((k,name0))
  points[ids.get(name0,name0)][k]=dict(r=int(v['bits']),t=float(t['cpu'])if t else None)
 for q in read('summary'):
  if q['candidate']not in ids:continue
  group=pairs[ids[q['candidate']]][ids.get(q['reference'],q['reference'])]
  group[q['cfg']]=dict(bd=float(q['bd_611_pct']),y=float(q['bd_y_pct']),u=float(q['bd_u_pct']),v=float(q['bd_v_pct']),b=float(q['BQMall']),j=float(q['Johnny']),w=int(q['wins']))
 assert all(len(a)==2 for z in pairs.values() for a in z.values())
 data={}
 for i in modes:
  s=desc[i].copy()
  for c in cfgs:
   a=[dict(k=k,s=u['sequence'],q=int(u['qp']),**points[str(i)][k]) for k,u in cat.items() if u['config']==c]
   assert len(a)==8
   s[c]=dict(t=clk(c,i),pt=a)
  data[i]=s
 bundle=dict(models=data,pairs=pairs,points=points)
 s=(report/'view.tpl').read_text().replace('__JSON__',json.dumps(bundle,ensure_ascii=False,separators=(',',':')))
 put(out/'N1-V4.html',s)
 print(len(s))
if __name__=='__main__':generate()
