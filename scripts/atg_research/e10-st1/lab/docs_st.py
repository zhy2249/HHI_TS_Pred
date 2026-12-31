from core import *
import collections
dest=d/'results/atg_e10_mixed/st1'
page=d/'atg_e10_mixed'
def tab(n):return rows(tables/(n+'.csv'))
def ii(k,*cols):return {tuple(v[c]for c in cols):v for v in tab(k)}
desc={q['module']:q['name'] for q in rows(meta/'tools.csv')}
scope={'20':'划分','2':'跳过','13':'幅值'}
bd=['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']
def pct(x,dp=4,plus=False):return format(float(x),('+'if plus else '')+'.'+str(dp)+'f').replace('-','−')+'%'
def line(*row):return '| '+' | '.join(map(str,row))+' |'
def data(final):
 dest.mkdir(parents=True,exist_ok=True)
 subset='mean points qp curves qp_mean methods cases dev_rank shortlist syntax families work by_tid reconcile account native clean negative'.split()
 if final:subset+=' clock_summary clock_point access builds guards'.split()
 for t in subset:shutil.copy(tables/(t+'.csv'),dest/(t+'.csv'))
 for p in ['selection.json','catalog.csv']:shutil.copy(meta/p,dest/p)
 shutil.copy(root/'plan.md',dest/'plan.md')
 # The ST1 ledger stores a case catalog for the original streams and an experiment catalog for the curves.
 allrows=[];matrix=ii('methods','method')
 for t in tab('mean'):
  a=matrix[t['method'],]
  allrows.append(dict(experiment='E10_M1_ST1',id='ST1_'+t['method'],config=t['cfg']+'_HIGH',ST1=a['id'],scope=a['scope'],identity=a['sps'],classC='BQMall',classE='Johnny',points=8,reference='ST1_00_ref',anchor='catalog.csv',source_points='points.csv',results='curves.csv',qp='qp.csv',status='integer_rewrite_native_decode_pass',imputed=0))
 write(dest/'experiments.csv',allrows)
 write(tables/'experiments.csv',allrows)
def panels(final):
 result=ii('mean','cfg','method');methods=ii('methods','method')
 timing=ii('clock_summary','cfg','method') if final else {}
 access=ii('access','cfg','method')if final else {}
 work=ii('work','cfg','method')
 def clock(c,n):return pct(timing[c,n]['ratio_pct'],2)if final else '…'
 def dt(c,n):return float(timing[c,n]['ratio_pct'])if final else 0.
 ans=['| 来源 | LB 四点 | 节码点 | RA 四点 | 节码点 | LB 解码 | RA 解码 | 权值 B |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for n in codes[1:]:
  a,b=result['LB',n],result['RA',n]
  ans.append(line(n+' '+desc[n],pct(a['bd_611_pct']),a['won_points']+'/8',pct(b['bd_611_pct']),b['won_points']+'/8',clock('LB',n),clock('RA',n),methods[n,]['cells_i8_B']))
 shortlist=[]
 for c in ['LB','RA']:
  shortlist+=['### '+c+'_HIGH','','| 组合 | 开发节省 | 验证 BD | BQMall | Johnny | 节码点 | 解码比 | 权值 B |','|---|---:|---:|---:|---:|---:|---:|---:|']
  for z in tab('shortlist'):
   if z['cfg']!=c:continue
   n=z['method']
   shortlist.append(line(z['source']+' × '+scope[z['scope']],pct(z['dev_save_pct']),pct(z['val_bd611_pct']),pct(z['C']),pct(z['E']),z['val_wins']+'/8',clock(c,n),z['weight_B']))
  shortlist.append('')
 titles=['是否划分','划分方式','跳过','合并标志','合并索引','高级合并','预测模式','运动相关','根 CBF','分量 CBF','末位置','系数组','显著性','幅值','LFNST','变换工具','符号预测','变换跳过','滤波相关','其他']
 dom=['| 来源 | LB 贡献最大的三族 | RA 贡献最大的三族 |','|---|---|---|']
 for n in codes[1:]:
  vals=[]
  for c in ['LB','RA']:
   part=[s for s in tab('families') if s['cfg']==c and s['method']==n]
   agg=sorted((t for t in part if float(t['local_pct'])>0),key=lambda q:float(q['local_pct']),reverse=True)
   vals.append('，'.join(titles[int(x['family'])]+' '+pct(x['local_pct'],3)for x in agg[:3]))
  dom.append(line(n,*vals))
 raw=['| 配置 | 版本 | BQMall | Johnny | Y | U | V | 6∶1∶1 | 解码比 |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for t in tab('mean'):
  raw.append(line(t['cfg'],t['method'],pct(t['C_BQMall']),pct(t['E_Johnny']),*[pct(t[f])for f in bd],clock(t['cfg'],t['method'])))
 hv=['| 来源 | LB／RA 判断 | LB／RA 权值读取 | 上限判断／表 | LB／RA 访问 | 对象 |','|---|---:|---:|---:|---:|---|']
 for n in ['P','S','S_split01','F','R','R_split01','V','V_split01','M','X','K_f13']:
  a=methods[n,]
  def numbers(t,col):
   return ' / '.join(format(float(t[c,n][col]),'.2f')if (c,n) in t else '—' for c in ('LB','RA'))
  fetch=[];names0=[]
  for x in [('edge_segments_k','边界段'),('ref_pixel_k','亮度样点'),('motion_k','运动项'),('label_k','参考标签')]:
   if any(float(access.get((c,n),{}).get(x[0],0))for c in ('LB','RA')):
    fetch.append(numbers(access,x[0]));names0.append(x[1])
  hv.append(line(n,numbers(work,'tests_per_bin'),numbers(work,'weights_per_bin'),a['peak_tests']+' / '+a['peak_tables'],'<br>'.join(fetch)or '0','、'.join(names0)or '无此四类访问'))
 return {'SINGLE':'\n'.join(ans),'SHORT':'\n'.join(shortlist),'DOM':'\n'.join(dom),'RAW':'\n'.join(raw),'COST':'\n'.join(hv),'TIME_OFF':clock('LB','off')+'、'+clock('RA','off'),'TIME_S':clock('LB','S')+'、'+clock('RA','S'),'TIME_SS':clock('LB','S_split01')+'、'+clock('RA','S_split01'),'TIME_P':clock('LB','P')+'、'+clock('RA','P'),'TIME_R':clock('LB','R')+'、'+clock('RA','R'),'TIME_RS':clock('LB','R_split01')+'、'+clock('RA','R_split01'),'TIME_V':clock('LB','V'),'TIME_VS':clock('LB','V_split01')}
def put_join(f,source,items):
 t=(lab/source).read_text()
 for k,v in items.items():t=t.replace('@@'+k+'@@',v)
 assert '@@'not in t
 put(f,t)
def index(file,anchor,insert,token):
 txt=file.read_text()
 if token in txt:return
 assert txt.count(anchor)>=1,anchor
 txt=txt.replace(anchor,insert.strip()+'\n\n'+anchor,1)
 put(file,txt)
def sub():
 note='- 2026-12-26 · [ST1 单项、语法族及定向验证](atg_e10_mixed/st1_results.md) · [方法与复现](atg_e10_mixed/st1_methods.md) · [四点与时间](results/atg_e10_mixed/st1/README.md)'
 index(d/'README.md','- 2026-12-26 · [ST1 语法族快速',note,'st1_results.md')
 index(d/'results/README.md','- [E10-A0 逐语法族','- [ST1 单项与定向验证](atg_e10_mixed/st1/README.md) · [36 组](atg_e10_mixed/st1/experiments.csv) · [逐点](atg_e10_mixed/st1/points.csv)','atg_e10_mixed/st1/')
 for destfile in [page/'README.md',d/'results/atg_e10_mixed/README.md']:
  destpath='[ST1 各模块独立收益与定向验证](st1_results.md)'if destfile.parent==page else '[ST1 单项、语法族与定向验证](st1/README.md)'
  text=destfile.read_text()
  if destpath not in text:
   title,body=text.split('\n',1);put(destfile,title+'\n\n2026-12-26 · '+destpath+'\n'+body)
 e=d/'TS_Predictor_Experiment_Log.md';l=d/'TS_Predictor_Results_Ledger.md'
 index(e,next(s for s in e.read_text().splitlines()if s.startswith('## ')),(lab/'log_st.md').read_text(),'atg_e10_mixed/st1_results.md')
 index(l,next(s for s in l.read_text().splitlines()if s.startswith('## ')),(lab/'ledger_st.md').read_text(),'atg_e10_mixed/st1/README.md')
if __name__=='__main__':
 final='--final'in sys.argv
 data(final)
 sections=panels(final)
 put_join(page/'st1_results.md','results_st.md',sections)
 put_join(dest/'README.md','record_st.md',sections)
 if final:sub()
