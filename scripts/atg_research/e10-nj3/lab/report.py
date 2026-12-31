from catalog import *
from rate import led
def pc(v,n=4):
 return f'{float(v):.{n}f}%'.replace('-','−')if v not in (None,'')else '—'
def row(a):return '| '+' | '.join(map(str,a))+' |'
def grid(h,t):
 z=h.split();assert all(len(r)==len(z)for r in t),h
 return '\n'.join([row(z),row(['---']+['---:']*(len(z)-1)),*[row(q)for q in t]])
def build():
 v=idx(get('catalog'),'name');c=idx(get('comparisons'),'trial','ref','range','cfg');h=idx(get('component'),'f','variant','part','window','cfg')
 s=idx(get('summary'),'name','window','cfg')
 ac=idx(get('activity'),'name','scope','cfg')
 t=idx(measured()+ (get('timing_opt') if(tables/'timing_opt.csv').exists()else[]),'block','trial','ref','cfg')
 u=idx(get('marginal'),'scene','f','window','cfg')
 def timing(k,r,base,conf):return t.get((k,r,base,conf),{}).get('pct','')
 def pairs(r,base,stage='main'):return [pc(timing(stage,r,base,c0),2)for c0 in cfgs]
 def p(s1,r,w='main'):
  return [pc(c[real(s1),real(r),w,cj]['bd_611_pct'])for cj in cfgs]
 def main(n):return [pc(v[n,]['main'+j])for j in cfgs]
 def delta(n):return [pc(v[n,]['main'+j+'_delta'])for j in cfgs]
 def old(n):return [pc(v[n,][j+'_ref_cpu'],2)for j in cfgs]
 def clock0(n):return [pc(v[n,][j+'_cpu'],2)for j in cfgs]
 def rate_grid(names):
  rows0=[]
  for n in names:
   q=v[n,];rows0.append([n,q['id'],q['tables'],q['weight_B'],*main(n),q['ref'],*delta(n),*clock0(n)])
  return grid('版本 宏 表数 权值B LB RA 同范围原表 LB增量 RA增量 LB时间 RA时间',rows0)
 def alt(names):
  return grid('版本 参照 主窗LB 主窗RA 补窗LB 补窗RA 追加LB 追加RA 扩展LB 扩展RA',[[n,v[n,]['ref'],*[pc(v[n,][w+c0+'_delta'])for w in windows for c0 in cfgs]]for n in names])
 solo=['N5-R','N5-S','N5-M','N5-P','N4-R','N4-S','N4-M','N4-W4','N2-R','N2-S','N3-R','N3-S','N3-M','N6-R','N6-S','N6-P']
 details=[]
 for f in [5,4,2,3,6]:
  for i,label in enumerate(parts[f]):
   a=[h[str(f),'S',str(i+1),'main',c0] for c0 in cfgs];n=a[0]['solo']
   details.append([v[n,]['number'],label,v[n,]['id'],v[n,]['tables'],*[pc(x[k])for k in ['standalone','vs_old','last']for x in a],*clock0(n)])
 sub=grid('编号 任务 宏 表 LB独立 RA独立 LB对原 RA对原 LB末加 RA末加 LB时间 RA时间',details)
 marg=grid('家族 LB独立 RA独立 LB末加 RA末加 LB仅替换原五族 RA仅替换原五族 LB仅回填整模 RA仅回填整模',[[f'N{f}',*[pc(u['S',str(f),'main',j][k])for k in ['standalone','last','in_5','in_F']for j in cfgs]]for f in priority])
 focus=['R-45','S-45','M-45','P-45','R-5','S-5','P-5','S-only45_5','R-F','S-only45_F','S-F','P-F','R-MF','S-MF','P-MF']
 comp_pairs=[('S-45','N4-S'),('S-45','N5-S'),('S-45','S-only4_45'),('S-45','S-only5_45'),('S-45','M-45'),('S-F','S-only45_F'),('P-F','P-only45_F'),('S-MF','R-F'),('P-MF','R-F')]
 cp=grid('测试 参照 LB主窗 RA主窗 LB七片 RA四片C',[[z,y,*p(z,y),*[pc(c[z,y,w,w[:2]]['bd_611_pct'])for w in ['LB7','RAC']]]for z,y in comp_pairs])
 cohort=grid('版本 LB四片C LB三片E LB七片 RA四片C 对原LB七片 对原RA四片C',[[z,*[pc(v[z,][k])for k in ('LBC','LBE','LB7','RAC','LB7_delta','RAC_delta')]]for z in solo+focus])
 diag=idx([r for r in get('factor')if r['role']=='locked'],'base','kind','window','cfg')
 factors=grid('版本 去反向LB 去反向RA 去倍数LB 去倍数RA 仅门控LB 仅门控RA 轮流独占LB 轮流独占RA 补窗去反向LB 补窗去反向RA',[[n,*[pc(diag.get((n,k,w,j),{}).get('bd_611_pct',''))for k,w in [('abs','main'),('sign','main'),('gate','main'),('one','main'),('abs','hold')]for j in cfgs]]for n in ['N5-S','N5-M','N5-P','N4-S','N4-M','N2-S','N3-S','N6-S']])
 reach=grid('版本 配置 非零活跃单元 多任务共用 反向共用 共用访问占比 反向访问占比',[[x['trial'],x['cfg'],x['live'],x['shared'],x['opposite'],pc(100*int(x['shared_access'])/int(x['reads']),2),pc(100*int(x['opposite_access'])/int(x['reads']),2)]for x in get('reach')])
 tags=idx(get('shares'),'f','variant','part','scope','cfg')
 shares=grid('家族 子项 LB分摊 RA分摊 LB相对原表增加 RA相对原表增加',[[str(f),name,*[pc(tags[str(f),'S',str(i+1),'main',cj][a])for a in ('benefit','improvement')for cj in cfgs]]for f in [5,4]for i,name in enumerate(parts[f])])
 use=grid('版本 表数 LB每生效位 RA每生效位 LB每常规位 RA每常规位 峰值 LB时间比原表 RA时间比原表',[[z,v[z,]['tables'],*[f"{float(ac[z,'main',cj][field]):.3f}"for field in ('per_active','per_regular')for cj in cfgs],max(int(ac[z,'main',cj]['peak'])for cj in cfgs),*old(z)]for z in solo+['R-45','S-45','M-45','R-5','S-5','P-5']])
 duration=[]
 for z in ['N5-S','N4-S','N2-S','N3-S','N6-S','S-45','M-45','S-5','P-5','S-only45_F','S-F','P-F','S-MF','P-MF']:
  q=v[z,];b=q['timing'];ref=q['ref'];refold='old:'+('R-F'if ref=='R-MF'else ref)
  if not b:continue
  duration.append([z,b,*clock0(z),ref,*old(z),*pairs(z,refold,b)])
 times=grid('版本 批次 LB比Current RA比Current 同工程参照 LB比参照 RA比参照 LB比旧程序 RA比旧程序',duration)
 tr=[]
 for batch,ns in [('main',['N4-S','N5-S','S-45','M-45']),('joint',['S-5','S-only45_F','P-F']),('opt',['S-45','M-45'])]:
  for z in ns:
   for j in cfgs:
    ref=v[z,]['ref'];x=t.get((batch,z,ref,j))
    if x:tr.append([batch,z,j,ref,x['n'],pc(x['pct'],2),pc(x['low'],2)+'～'+pc(x['high'],2),x['faster']+'/8',x['worst'],pc(x['peak'],2)])
 bands=grid('批次 模式 配置 参照 轮数 用时比 各轮范围 更快点 最坏点 最坏比',tr)
 dev=idx(get('develop'),'f','variant')
 dev0=[]
 for g in priority:
  for i in dict.fromkeys([sel[g,'lead'],sel[g,'peak'],sel[g,'natural'],sel[g,'matched'],'Fixed','Private','Equal']):
   q=dev[str(g),i];dev0.append([f'N{g}',i,q['n'],q['cap'],q['active'],*[f"{float(q[k]):.1f}"for k in ['fitLB','fitRA','valLB','valRA','score']]])
 valid=grid('族 训练名 表数 前缀上限 各任务启用 拟合LB 拟合RA 开发LB 开发RA 选择分数',dev0)
 devdat=get('bvi');events=grid('家族 任务数 候选地址数 原事件数 入样事件数',[[f'N{g}',ntag[g],width[g],*[f'{sum(int(q[col])for q in devdat if int(q["family"])==g):,}'for col in ('count','kept')]]for g in priority])
 parts0=grid('版本 配置 Y U V 6∶1∶1',[[z,cj,*[pc(s[z,'main',cj][k],5)for k in led.BD]]for z in ['N4-S','N5-S','R-45','S-45','M-45','S-5','P-5','R-F','S-only45_F','S-F','P-MF']for cj in cfgs])
 text=(lab/'report.md.in').read_text()
 values=dict(solo=rate_grid(solo),sub=sub,focus=rate_grid(focus),marg=marg,cp=cp,cohort=cohort,factors=factors,reach=reach,shares=shares,use=use,times=times,bands=bands,valid=valid,events=events,parts=parts0,windows=alt(['N4-S','N5-S','N2-S','N3-S','N6-S','S-45','M-45','S-only45_F','S-5','P-5']))
 for name in ['hardware','extra','handoff','build']:
  q=root/'work'/(name+'.md')
  values[name]=q.read_text().strip()if q.exists()else '待核验'
 for k,x in values.items():text=text.replace('@@'+k+'@@',x)
 assert '@@'not in text
 put(release/'NJ3.md',text)
if __name__=='__main__':build()
