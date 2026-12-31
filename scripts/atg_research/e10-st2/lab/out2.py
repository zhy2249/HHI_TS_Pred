from study2 import *
dst=d/'results/atg_e10_mixed/st2';home=d/'atg_e10_mixed'
def ln(*c):return '| '+' | '.join(map(str,c))+' |'
def fmt(x,n=4):
 v=float(x)
 if abs(v)<.5*10**-n:v=0
 return format(v,'.'+str(n)+'f').replace('-','−')
def pct(x,n=4):return fmt(x,n)+'%'
def mini(name,fields,drop=()):
 r=read(name)
 def val(k,t):
  if k.startswith('bd_') or k.endswith('_pct')or k in ('cpu','ref_cpu','C611','E611','header_free611'):return format(float(t),'.12g') if t else t
  return t
 output=[{k:val(k,v[k])for k in fields.split()}for v in r if not drop or v['comparison']not in drop]
 write(dst/(name+'.csv'),output)
def numeric(done):
 dst.mkdir(exist_ok=True,parents=True)
 for n in ['cases','syntax','direct','shares','access','work','backgrounds','builds','native','experiments','banks','fields','vs_ST1','pilot']+(['matrix','families','clock_summary','paired_clock','jitter','jitter_by_cfg','guards']if done else[]):
  shutil.copyfile(tables/(n+'.csv'),dst/(n+'.csv'))
 for n in ('catalog.csv','freeze.json'):shutil.copyfile(meta/n,dst/n)
 shutil.copyfile(root/'plan.md',dst/'plan.md')
 mini('curves','cfg scope subject comparison model reference seq measured_points imputed_points bd_y_pct bd_u_pct bd_v_pct bd_611_pct header_free611 wins status')
 mini('points','case cfg seq qp mask model scope bits ref_bits signal_bits bytes anchor_rate_kbps test_rate_kbps test_psnr_y_db test_psnr_u_db test_psnr_v_db validity')
 mini('qp','cfg scope model reference seq qp rate_delta_pct bd_y_pct bd_u_pct bd_v_pct bd_611_pct status')
 mini('qp_mean','cfg scope model reference qp rate_delta_pct bd_y_pct bd_u_pct bd_v_pct bd_611_pct')
 if done:mini('clock_points','cfg case seq qp scope model rounds core cpu ref_cpu ratio_pct peak_kib')
def render(done):
 mat=ix(read('matrix'if done else'draft'),'cfg','scope','source')
 direct=ix(read('direct'),'cfg','scope','model','reference')
 timing=ix(read('clock_summary'),'cfg','scope','model')if done else {}
 workload=ix(read('work'),'cfg','scope','model')
 comp=ix(read('vs_ST1'),'cfg','source')
 def timer(cfg,n,g='-1'):return pct(timing[cfg,g,n]['ratio_pct'],2)if done else '…'
 def val(z,key):return pct(z[key],2) if done else '…'
 text=['| 配置 | 来源 | 独立 BD | 加入另外三源后的 BD | 独立解码 | 加入后的解码比 | 独立胜点 | 增量胜点 |',
 '|---|---|---:|---:|---:|---:|---:|---:|']
 raw=['| 配置 | 候选 | 参考 | Y | U | V | 6∶1∶1 | BQMall | Johnny | 胜点 |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
 brief=['| 配置 | 候选 | 参考 | Y | U | V | 6∶1∶1 |','|---|---|---|---:|---:|---:|---:|']
 cost=['| 来源 | 树节点 B | 有效固定 B | 平均判断 LB / RA | 平均节点读取 LB / RA | 判断上限 | 加入三源后判断净变化 LB / RA |','|---|---:|---:|---:|---:|---:|---:|']
 oldtab=['| 来源 | LB ST1 | LB ST2 | RA ST1 | RA ST2 |','|---|---:|---:|---:|---:|']
 for n in ['H','S','P','F','HSPF']:
  w=workload['LB','-1',n]
  numbers=lambda col:' / '.join(fmt(workload[c,'-1',n][col],2)for c in ['LB','RA'])
  cost.append(ln(n,w['bank_B'],w['active_model_B'],numbers('tests_per_bin'),numbers('nodes_per_bin'),w['tests_worst'],' / '.join(fmt(mat[c,'-1',n]['marg_tests_per_bin'],2)for c in ['LB','RA'])if len(n)==1 else '—'))
  if n!='HSPF':oldtab.append(ln(n,*[pct(comp[c,n][k+'_611'])for c in ['LB','RA']for k in ['ST1','ST2']]))
 for c in ['LB','RA']:
  for s in 'HSPF':
   u=mat[c,'-1',s]
   text.append(ln(c,s+' '+source_cn[s],pct(u['solo_bd_611_pct']),pct(u['marg_bd_611_pct']),val(u,'solo_cpu_pct'),val(u,'marg_cpu_pct'),u['solo_wins']+'/8',u['marg_wins']+'/8'))
  j=direct[c,'-1','HSPF','Current']
  text.append(ln(c,'**HSPF 联合**','**'+pct(j['bd_611_pct'])+'**','—',timer(c,'HSPF'),'—',j['wins']+'/8','—'))
  for n in [name for name in codes[1:]]+['SPF','HPF','HSF','HSP']:
   x=len(raw)-2
   if x%19<15:t=direct[c,'-1',n,'Current']
   else:t=direct[c,'-1','HSPF',n]
   b=[pct(t[k])for k in led.BD]
   raw.append(ln(c,t['model'],t['reference'],*b,pct(t['C611']),pct(t['E611']),t['wins']+'/8'))
   if n in ['H','S','P','F','HSPF'] or t['reference']!='Current':brief.append(ln(c,t['model'],t['reference'],*b))
 keysets=[(2,0),(2,1),(4,0),(8,10),(2,2),(1,7),(8,9),(1,13)]
 focus=['| 组合 | LB 独立 | LB 增量 | RA 独立 | RA 增量 | LB 解码 独立 / 增量 | RA 解码 独立 / 增量 |','|---|---:|---:|---:|---:|---:|---:|']
 for m1,g in keysets:
  a,b=[mat[c,str(g),codes[m1]] for c in ['LB','RA']]
  focus.append(ln(codes[m1]+' × '+caption(g),*[pct(w[h+'bd_611_pct'])for w in (a,b)for h in ['solo_','marg_']],*[' / '.join(val(w,h+'cpu_pct')for h in ['solo_','marg_'])for w in (a,b)]))
 grid=[]
 for c in ['LB','RA']:
  grid+=['### '+c+'_HIGH','','| 族与目标 | H 历史 | S 空间 | P 路径 | F 频域 |','|---|---:|---:|---:|---:|']
  for g in range(20):
   vals=[]
   for n in 'HSPF':
    q=mat[c,str(g),n]
    vals.append(' / '.join(fmt(q[p+'bd_611_pct'])for p in ['solo_','marg_'])if q['support']=='active'else '无输入')
   grid.append(ln('%02d '%g+caption(g),*vals))
  grid.append('')
 item={n:'\n'.join(v)for n,v in [('MAIN',text),('RAW',raw),('BRIEF',brief),('COST',cost),('FOCUS',focus),('ST1',oldtab),('GRID',grid)]}
 item['OFF']='、'.join(timer(c,'off')for c in ['LB','RA'])
 item['JOINT_TIME']='、'.join(timer(c,'HSPF')for c in ['LB','RA'])
 if done:
  lines=[]
  for cfg in ['LB','RA']:
   r=timing[cfg,'-1','HSPF']
   lines.append(f"{cfg} 的四源整轮范围为 {pct(r['round_low_pct'],2)}～{pct(r['round_high_pct'],2)}，最慢点 {r['worst']} 为 {pct(r['worst_pct'],2)}。")
  item['SPREAD']=''.join(lines)
 else:item['SPREAD']='…'
 item['JITTER']='、'.join(pct(t['p10'],2)+'～'+pct(t['p90'],2)for t in read('jitter_by_cfg')) if done else '…'
 return item
def page(tgt,src,items):
 s=(lab/src).read_text()
 for k,v in items.items():s=s.replace('@@'+k+'@@',v)
 assert '@@'not in s
 put(tgt,s)
def add(f,before,txt,key):
 t=f.read_text()
 if key in t:return
 i=t.index(before)
 put(f,t[:i]+txt.strip()+'\n\n'+t[i:])
def index(items):
 add(d/'README.md','- 2026-12-26 · [ST1 单项','- 2026-12-26 · [ST2 四源全语法族结果](atg_e10_mixed/st2_results.md) · [训练与验证](atg_e10_mixed/st2_methods.md) · [独立与增量](results/atg_e10_mixed/st2/README.md)','st2_results.md')
 add(d/'results/README.md','- [ST1 单项','- [ST2 四源、20 族、两配置](atg_e10_mixed/st2/README.md) · [160 行主表](atg_e10_mixed/st2/families.csv) · [逐点](atg_e10_mixed/st2/points.csv)','atg_e10_mixed/st2/')
 for path,txt,key in [(home/'README.md','2026-12-26 · [ST2 四源开放训练与增量收益](st2_results.md)','st2_results.md'),(d/'results/atg_e10_mixed/README.md','2026-12-26 · [ST2 四源与 20 族的逐点统计](st2/README.md)','st2/README.md')]:
  add(path,'2026-12-26 · [ST1',txt,key)
 for journal,template,token in [('Experiment_Log','journal2.md','atg_e10_mixed/st2_results.md'),('Results_Ledger','reg2.md','atg_e10_mixed/st2/README.md')]:
  f=d/f'TS_Predictor_{journal}.md'
  s=(lab/template).read_text().replace('@@BRIEF@@',items['BRIEF'])
  add(f,'## 2026-12-26 · E10-M1-ST1',s,token)
if __name__=='__main__':
 done='--final'in sys.argv
 numeric(done)
 a=render(done)
 page(home/'st2_results.md','result2.md',a)
 page(dst/'README.md','numeric2.md',a)
 if done:index(a)
