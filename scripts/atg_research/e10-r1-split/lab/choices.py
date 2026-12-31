from route import *
metrics=('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')
seqs=['BQMall','Johnny'];cfgs=['LB','RA']
def points():
 a=get('base_points')
 if (tables/'cross_points.csv').exists():a+=get('cross_points')
 p0=idx(a,'method','case')
 for k,s in cat.items():
  row=p0[groupkey(1,0),k]
  p0['Current',k]=dict(row,method='Current',bits=row['ref_bits'],header='0',rate=row['ref_rate'],digest=s['source'],mode=0)
 return p0
def getcurve(p0,u,v,c,title,noheader=False):
 entries=[];wins=0
 for k,t in cat.items():
  if t['config']!=c or t['sequence']!=title:continue
  a,b=[p0[r,k] for r in (u,v)]
  assert a['source']==b['source']==t['source']
  d0=dict(qp=int(t['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
  for tag,rec in [('test',a),('anchor',b)]:
   d0[tag+'_rate_kbps']=(int(rec['bits'])-int(rec['header'])*int(noheader))*int(t['fps'])/1000/int(t['frames'])
   for z in 'yuv':
    assert float(rec[z])==float(t[z]);d0[tag+'_psnr_'+z+'_db']=float(t[z])
  entries.append(d0);wins+=int(a['bits'])<int(b['bits'])
 assert sorted(q['qp']for q in entries)==[22,27,32,37]
 z=led.sequence_result(entries);assert z['status']=='complete'and not z['imputed_points']
 return dict(seq=title,wins=wins,**{s:z[s]for s in metrics})
def cost(d,u,c,titles=seqs,free=False,ref='Current'):
 return stats.mean(getcurve(d,u,ref,c,x,free)[metrics[-1]]for x in titles)
def choose():
 p0=points()
 def rank(keys,titles):
  z={k:stats.mean(cost(p0,v,c,titles,True)for c in cfgs)for k,v in keys.items()}
  return min(z,key=z.get),z
 routes=[];new=[];controls=plans();nxt=202
 def register(k,route,note,t=0):
  nonlocal nxt
  s=''.join(route);old=next((r for r in controls+new if r['route']==s),None)
  if not old:
   old=spec(nxt,k,'跨组'if not t else '细分合开',s,note,t);new.append(old);nxt+=1
  routes.append(dict(alias=k,used=old['name'],mode=old['mode'],route=s,definition=note))
 for r in controls[-3:]:register(r['name'],r['route'],r['detail'])
 for j,titles in enumerate([seqs,[seqs[0]],[seqs[1]]]):
  su=[];fine=blank();info='、'.join(titles)
  for t,ii in bins.items():
   keys={g:groupkey(g,t)for g in cohorts}
   g,v=rank(keys,titles);su.append(g)
   for i in ii:
    keys={g:unitkey(g,t,1<<(i-ii.start))for g in cohorts}
    h,w=rank(keys,titles)
    fine[i]=str(h if w[h]<0 else 0)
  if j==0:
   register('X4',each(su),'全窗按整族选择')
   register('X5',fine,'全窗按语法子项选择')
   for t,ii in bins.items():
    branch=blank()
    for i in ii:branch[i]=fine[i]
    if any(v!='0'for v in branch):register(f'X5_N{t}',branch,'子项合开 N'+str(t),t)
   for t,ii in bins.items():
    branch=fine.copy()
    for i in ii:branch[i]='0'
    register(f'X5_drop{t}',branch,'细分混用去掉 N'+str(t))
  else:
   register('F'+str(j),each(su),'只从 '+info+' 选整族')
   register('S'+str(j),fine,'只从 '+info+' 选子项')
 # One uniform mixture between temporal and non-temporal sources at syntax boundaries.
 alt=blank();alt[:20]=list('31132332223222223131')
 register('X6',alt,'结构对照，按语法固定交叉三种来源')
 validate(controls+new);write(tables/'routes.csv',routes);log(routes)
 return new
if __name__=='__main__':
 led.self_test();a=choose();replay(a,'cross',2)
 p0=points();log('full routes')
 for q in get('routes'):
  if q['alias'].startswith('X5_'):continue
  print(q['alias'],q['used'],q['route'],*[round(cost(p0,q['used'],c),5)for c in cfgs],flush=True)

