from analysis_ma import *
dst=d/'results/atg_e10_mixed/ma1';home=d/'atg_e10_mixed'
def pp(v,dec=4):
 if v is None or v=='':return '—'
 a=float(v)
 if abs(a)<.5*10**(-dec):a=0
 return ('%.*f'%(dec,a)).replace('-','−')
def pct(v,dec=4):return pp(v,dec)+('%'if v not in ('',None)else'')
def ln(*x):return '| '+' | '.join(map(str,x))+' |'
def backup(live):
 dst.mkdir(exist_ok=True,parents=True)
 for f in ['catalog.csv','protocol.csv','C0.json']:shutil.copy(meta/f,dst/f)
 shutil.copy(root/'plan.md',dst/'plan.md')
 for key in ['syntax','work','capacity','results','cases','fitting','guards','native','rejected','programs','reconstruction']+(['bundles','families','restricted','clock_summary','clock_jitter']if live else []):
  shutil.copy(tables/(key+'.csv'),dst/(key+'.csv'))
 def small(key,cols):
  lines=read(key)
  number={'bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','raw_delta_pct','ratio_pct','vs_A8_pct','delta_pct','noheader','cpu','ref_cpu','A8_cpu'}
  def cell(k,v):
   return format(float(v),'.12g')if k in number and v else v
  write(dst/(key+'.csv'),[{k:cell(k,t[k])for k in cols.split()}for t in lines])
 small('points','cfg run case seq start frames qp ip ref_bits bits signal_bits file_bytes anchor_rate_kbps test_rate_kbps test_psnr_y_db test_psnr_u_db test_psnr_v_db delta_pct status')
 small('curves','cfg candidate ref usage seq measured_points imputed_points bd_y_pct bd_u_pct bd_v_pct bd_611_pct noheader wins ties status')
 small('qp','cfg candidate ref seq qp raw_delta_pct bd_y_pct bd_u_pct bd_v_pct bd_611_pct status')
 small('qp_mean','cfg candidate ref qp raw_delta_pct bd_y_pct bd_u_pct bd_v_pct bd_611_pct')
 if live:small('clock_points','cfg method case seq qp core rounds cpu ref_cpu A8_cpu ratio_pct vs_A8_pct peak_kib')
def present(live):
 def use(k):return read(k if live else k+'_rd')
 a=ix(use('bundles'),'cfg','run');f=ix(use('families'),'cfg','group','family');b=ix(use('restricted'),'cfg','run')
 r=ix(read('results'),'cfg','candidate','ref')
 clocks=ix(read('clock_summary'),'cfg','method')if live else {}
 def seconds(c,n):return pct(clocks[c,n]['ratio_pct'],2) if live else '待计时'
 def two(n):return ' / '.join(seconds(c,n)for c in ['LB','RA'])
 all0=['| 版本 | 启用范围 | LB BD | RA BD | LB 保留 | RA 保留 | LB 解码 | RA 解码 | 表数 |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 mtx=['| 语法 | 组 1 LB / RA | 组 2 LB / RA | 组 3 LB / RA |','|---|---:|---:|---:|']
 for g in [1,2,3]:
  for j in (0,1,2,3,4,5,6,7):
   n=label(g,j);v=[a[c,n]for c in ('LB','RA')]
   all0.append(ln(('**'+n+'**'if j==0 else n),description(g,j),*[pct(u['bd_611_pct'])for u in v],*[pct(u['retained_pct'],1)for u in v],seconds('LB',n),seconds('RA',n),v[0]['eligible_tables']))
 for i in range(20):
  q=[]
  for g in ('1','2','3'):
   u=[f[c,g,str(i)]for c in ('LB','RA')]
   q.append(' / '.join(pp(x['loss_bd_611_pct'])for x in u)if int(u[0]['eligible_tables'])else'无表')
  mtx.append(ln('%02d '%i+titles[i],*q))
 stmt=['| 版本 | 评分条件 | LB BD | RA BD | LB 对 A8 | RA 对 A8 | LB 解码 | RA 解码 | 可分单元 |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for g in indices:
  for i in extra(g):
   n=label(g,i)
   x,y=b['LB',n],b['RA',n]
   stmt.append(ln(n,'全量重训'if i==fullmap[g]else description(g,i),pct(x['bd_611_pct']),pct(y['bd_611_pct']),pct(x['vs_original']),pct(y['vs_original']),seconds('LB',n),seconds('RA',n),x['free_cells']))
 cost=['| 版本 | 启用表项 B | LB 读表 / 判断 | RA 读表 / 判断 | LB 解码比 | RA 解码比 |','|---|---:|---:|---:|---:|---:|']
 work=ix(read('work'),'cfg','run')
 for n in ('G1_A8','G1_A4','G1_A6','G2_A8','G2_A4','G2_A6','G2_A7','G2_B5','G2_B7','G2_B8','G2_C0','G3_A8','G3_A4','G3_A6','G3_A7'):
  cost.append(ln(n,work['LB',n]['table_B'],*[' / '.join(pp(work[c,n][s],2)for s in ('reads_per_bin','checks_per_bin'))for c in ['LB','RA']],seconds('LB',n),seconds('RA',n)))
 raw=['| 配置 | 版本 | Y | U | V | 6∶1∶1 | BQMall | Johnny | 节码点 | 时间比 |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 brief=[raw[0],raw[1]]
 for c in ('LB','RA'):
  for g in range(1,4):
   for i in list(range(8))+extra(g):
    n=label(g,i);t=r[c,n,'Current'];l=ln(c,n,*[pct(t[k])for k in [*led.BD,'BQMall','Johnny']],t['wins']+'/8',seconds(c,n))
    raw.append(l)
    if i in (0,4,6,7,fullmap[g]):brief.append(l)
 items={k:'\n'.join(v)for k,v in [('MAIN',all0),('LOSS',mtx),('REFIT',stmt),('WORK',cost),('NUM',raw),('BRIEF',brief)]}
 items.update({n:two(n)for n in [label(g,x)for g in indices for x in plan(g)]+['off']})
 if live:
  jitter=[]
  for cfg in ['LB','RA']:
   p=read('timing')
   arr=[]
   for k in cat:
    if cat[k]['config']!=cfg:continue
    w=[float(t['cpu']) for t in p if t['method']=='Current'and t['case']==k and t['round'].startswith('Q')]
    assert len(w)==16
    avg=stats.median(w);arr.extend(100*z/avg for z in w)
   z=stats.quantiles(arr,n=10,method='inclusive');jitter.append(f'{cfg} {pct(z[0],2)}～{pct(z[-1],2)}')
  items['JITTER']='，'.join(jitter)
  lines=[]
  for g in (1,2,3):
   for c in ('LB','RA'):
    t=clocks[c,label(g,0)]
    lines.append(ln(g,c,seconds(c,label(g,0)),pct(t['low_round_pct'],2)+'～'+pct(t['high_round_pct'],2),t['worst'],pct(t['worst_pct'],2)))
  items['DURATION']='\n'.join(lines)
 else:items['DURATION']=items['JITTER']='待计时'
 items['TIMING_NOTES']=(lab/'time_note.md').read_text()if (lab/'time_note.md').exists() else '待计时'
 return items
def page(src,vals):
 t=(lab/src).read_text()
 for key,v in vals.items():t=t.replace('@@'+key+'@@',v)
 assert '@@'not in t,re.findall('@@[^@]+@@',t)
 return t
def register(vals):
 def add(f,before,tag,text0):
  t=f.read_text()
  if tag in t:return
  i=t.index(before);put(f,t[:i]+text0.strip()+'\n\n'+t[i:])
 add(d/'README.md','- 2026-12-26 · [ST2 四源','ma1_results.md','- 2026-12-26 · [MA1 原三组消融](atg_e10_mixed/ma1_results.md) · [方法与开关](atg_e10_mixed/ma1_methods.md) · [直接对照和计时](results/atg_e10_mixed/ma1/README.md)')
 add(home/'README.md','2026-12-26 · [ST2','ma1_results.md','2026-12-26 · [MA1 原权值语法消融与受限特征重训](ma1_results.md)')
 add(d/'results/README.md','- [ST2 四源','atg_e10_mixed/ma1/','- [MA1 原三组消融数据](atg_e10_mixed/ma1/README.md) · [120 行逐族对照](atg_e10_mixed/ma1/families.csv) · [逐点](atg_e10_mixed/ma1/points.csv)')
 add(d/'results/atg_e10_mixed/README.md','2026-12-26 · [ST2','ma1/README.md','2026-12-26 · [MA1 三组消融与受限训练](ma1/README.md)')
 for file,temp in [('Experiment_Log','log_ma.md'),('Results_Ledger','reg_ma.md')]:
  add(d/f'TS_Predictor_{file}.md','## 2026-12-26 · E10-M1-ST2','## 2026-12-26 · E10-M1-MA1',page(temp,vals))
if __name__=='__main__':
 live='--final'in sys.argv
 backup(live);items=present(live)
 put(home/'ma1_results.md',page('report_ma.md',items));put(dst/'README.md',page('records_ma.md',items))
 if live:register(items)
