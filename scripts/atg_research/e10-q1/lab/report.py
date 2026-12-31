from qbase import *
from metrics import led
def pc(v,n=4):
 return '—'if v in ('',None)else (f'{float(v):.{n}f}%').replace('-','−')
def pp(v):
 return ('—'if v in ('',None)else f'{float(v):+.3f}'.replace('-','−'))
def row(a):return '| '+' | '.join(map(str,a))+' |'
def grid(h,t):
 z=h.split();assert all(len(r)==len(z)for r in t),h
 return '\n'.join([row(z),row(['---']+['---:']*(len(z)-1)),*[row(q)for q in t]])
primary=['Q','N','Full','Empty','SetA','SetB','SetC','SetD','N+SetA','N+SetB','N+SetC','N+SetD']
def data():
 dd=idx(get('direct'),'trial','ref','scope','cfg')
 tt=idx(get('timing'),'trial','ref','cfg')
 key=idx(get('key'),'name','cfg')
 access=idx(get('access'),'f','cfg');res=idx(get('resources'),'name','cfg')
 return dd,tt,key,access,res
def make():
 dd,tt,key,access,res=data()
 def r(n,k='Current',w='main',c='LB'):
  return dd[real(n),real(k),w,c]
 def x(n,k='Current',w='main',c='LB'):
  return pc(r(n,k,w,c)['bd_611_pct'])
 def pair(n,k='Current'):
  return [x(n,k,'main',c)for c in cfgs]
 def tpair(n,k='Current'):
  return [pc(tt[real(n),real(k),c]['ratio'],2)for c in cfgs]
 def extended(n,k='Current'):return [x(n,k,w,w[:2])for w in ['LB7','RAC']]
 def spread(n,k):
  return [x(n,k,v,c)for v in ('main','hold','extra','later')for c in cfgs]
 def per(q,f):return [pc(key[q,c][f])for c in cfgs]
 def subgroup(n):
  q=byname[n];return [n,q['id'],q['n'],q['weight_B'],*pair(n),*tpair(n)]
 ready=[]
 for g in F:
  n=qlabel(g);q=key[n,'LB']
  ready.append([n,tags[g],q['id'],q['off'],q['tables'],q['weight_B'],*per(n,'solo'),*per(n,'last_Full'),*tpair(n)])
 tables0=dict()
 tables0['summary']=grid('版本 宏 表数 权值B LB独立 RA独立 LB时间 RA时间',[subgroup(k)for k in ['Current','Empty','Q','N','Full']])
 tables0['key']=grid('族 名称 单开宏 去一宏 表数 权值B LB单开 RA单开 LB末加 RA末加 LB单开时间 RA单开时间',ready)
 detail=[]
 for g in F:
  n=qlabel(g)
  for c in cfgs:
   a=key[n,c];b=access[str(g),c]
   detail.append([n,c,pc(a['solo']),pc(a['same_header']),pc(a['add_N']),pc(a['last_Q']),pc(a['last_Full']),pc(a['remove']),pc(b['gain']),str(a['wins'])+'/8'])
 tables0['detail']=grid('族 配置 单开 同标识 六项后添加 Q内末加 整模末加 去除代价 名义节省 胜点',detail)
 tables0['hold']=grid('族 LB七片单开 RA四片C单开 LB七片末加 RA四片C末加 LB胜点 RA胜点',[[qlabel(g),*per(qlabel(g),'expanded_solo'),*per(qlabel(g),'expanded_last'),*[key[qlabel(g),c]['expanded_wins']+'/'+key[qlabel(g),c]['expanded_points']for c in cfgs]]for g in F])
 tables0['groups']=grid('对照 主LB 主RA 补LB 补RA 追加LB 追加RA 扩展LB 扩展RA',[[u+' / '+k,*spread(u,k)] for u,k in [('Full','Current'),('N','Current'),('Q','Current'),('Full','N'),('Q','Empty')]+[('Full','Full-'+qlabel(g))for g in F]])
 tables0['classes']=grid('族或模式 LB四片C LB三片E LB七片 RA四片C',[[n,*[x(n,'Current',w,w[:2])for w in ('LBC','LBE','LB7','RAC')]]for n in ['Full','N','Q']+list(map(qlabel,F))])
 tables0['bundles']=grid('版本 宏 表数 权值B LB对Current RA对Current LB时间 RA时间',[subgroup(u)for u in ['Q','SetA','SetB','SetC','SetD','Full','N+SetA','N+SetB','N+SetC','N+SetD']])
 tables0['trade']=grid('版本 LB对N RA对N LB对386 RA对386 LB七片对386 RA四片C对386 LB时间比386 RA时间比386',[[u,*pair(u,'N'),*pair(u,'Full'),*extended(u,'Full'),*tpair(u,'Full')]for u in ['N+SetA','N+SetB','N+SetC','N+SetD','Full-Q18','Full-Q17']if (u,'N','main','LB')in dd])
 tables0['activity']=grid('族 短档/上限 LB调用占比 RA调用占比 LB每次读表 RA每次读表 LB每常规位读表 RA每常规位读表',[[qlabel(g),str(spec[i]['short'])+'/'+str(spec[i]['n']),*[pc(access[str(g),c]['pc'],3)for c in cfgs],*[f"{float(access[str(g),c]['avg']):.2f}"if g!=12 else'—'for c in cfgs],*[f"{float(access[str(g),c]['lookup']):.4f}"for c in cfgs]]for i,g in enumerate(F)])
 tbl=[]
 for g in F:
  n=qlabel(g)
  if g==12:
   tbl.append([n,'0','0','0','0','—','—','—','—']);continue
  q=[key[n,c] for c in cfgs]
  tbl.append([n,*[pp(t['solo_pp'])for t in q],*[pp(t['last_pp'])for t in q],*[pp(t['min_pp'])+'～'+pp(t['max_pp'])for t in q],*[t['slower']+'/8'for t in q]])
 tables0['margins']=grid('族 LB单开净额 RA单开净额 LB末加净额 RA末加净额 LB末加轮间范围 RA末加轮间范围 LB更慢点 RA更慢点',tbl)
 tbl=[]
 for n,k in [('Internal','Current'),('Previous','Current'),('Full','Previous'),('Empty','Current'),('Empty','Internal'),('Q','Current'),('Q','Empty'),('N','Current'),('Full','Current'),('Full','N')]:
  for c in cfgs:
   q=tt[n,k,c]
   tbl.append([n,k,c,pc(q['ratio'],2),pp(q['delta_pp']),pp(q['round_low'])+'～'+pp(q['round_high']),q['worst'],pc(q['peak'],2)])
 tables0['times']=grid('测试 对照 配置 用时比 净额pp 净额四轮范围 最坏点 最坏比',tbl)
 tables0['efficiency']=grid('族 LB千次查询名义节码bit RA千次查询名义节码bit LB每KiB末加节省 RA每KiB末加节省',[[qlabel(g),*[f"{1000*float(access[str(g),c]['bit'])/int(access[str(g),c]['loads']):.3f}"for c in cfgs],*[pc(-float(key[qlabel(g),c]['last_Full'])*1024/int(key[qlabel(g),c]['weight_B']))for c in cfgs]]for g in active])
 tab0=[]
 for n in ['Q','Full','N']+list(map(qlabel,F)):
  for c in cfgs:
   q=r(n,'Current','main',c)
   tab0.append([n,c,*[pc(q[m],5)for m in led.BD],q['wins']+'/8',q['ties']+'/8'])
 tables0['components']=grid('单开或组合 配置 Y U V 6∶1∶1 胜点 平点',tab0)
 tables0['codes']=grid('族 单开 386减去 Q减去 N加上',[[qlabel(g),*[byname[real(prefix+qlabel(g))]['id']for prefix in ['','Full-','Q-','N+']]]for g in F])
 tables0['handoff']=(release/'Handoff.md').read_text().split('\n',1)[1].strip()
 tables0['time_note']=(root/'work/time_note.md').read_text().strip()
 tables0['rebuild']=str(sum(t['measure']==t['unpacked']for t in get('apps')))
 text=(lab/'report.in').read_text()
 for k0,v0 in tables0.items():text=text.replace('@@'+k0+'@@',v0)
 assert '@@'not in text
 put(release/'NJ3-Q1.md',text)
if __name__=='__main__':make()
