from core import *
from xml.sax.saxutils import escape,quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
from itertools import groupby
import os
F=root/'ST1-results.xlsx'
ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def col(k):
 s=''
 while k:
  k,j=divmod(k-1,26);s=chr(65+j)+s
 return s
def asxml(tag,txt):return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'+tag+txt
sheets=[]
fonts=[('193447',11,0),('FFFFFF',15,1),('245072',10,0),('FFFFFF',11,1),('075E69',11,1),('9D5908',11,0),('144984',11,1)]
fills=['none','gray125','153649','E9F1F7','00706B','F4F8FA','DEF2EF','FFF1CD','E5EFFD','FFFFFF','DCF0EF']
def font(c,n,b):
 return f'<font><sz val="{n}"/><color rgb="FF{c}"/><name val="Microsoft YaHei"/><family val="2"/>'+('<b/>' if b else '')+'</font>'
def fill(c):
 if c in ['none','gray125']:return f'<fill><patternFill patternType="{c}"/></fill>'
 return f'<fill><patternFill patternType="solid"><fgColor rgb="FF{c}"/><bgColor indexed="64"/></patternFill></fill>'
def sty(font,fill,fmt=0,align='left'):
 return f'<xf numFmtId="{fmt}" fontId="{font}" fillId="{fill}" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1" applyNumberFormat="1"><alignment horizontal="{align}" vertical="center" wrapText="1" indent="1"/></xf>'
styles=[sty(0,9),sty(1,2),sty(2,3),sty(3,4),sty(0,5),sty(4,6),sty(5,7,164,'right'),sty(6,8,164,'right'),sty(5,7,0,'right'),sty(0,9,0,'center'),sty(0,5,0,'center'),sty(6,8),sty(4,10,164,'right'),sty(0,9,164,'right'),sty(0,5,164,'right')]
style=asxml(f'<styleSheet xmlns="{ns}">','<numFmts count="1"><numFmt numFmtId="164" formatCode="0.0000%;-0.0000%;0.0000%"/></numFmts>'+f'<fonts count="{len(fonts)}">'+''.join(font(*v)for v in fonts)+'</fonts>'+f'<fills count="{len(fills)}">'+''.join(fill(v) for v in fills)+'</fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'+f'<cellXfs count="{len(styles)}">'+''.join(styles)+'</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
def cell(q,i,c):
 s=9 if i%2 else 10
 if isinstance(c,tuple):c,s=c
 elif isinstance(c,str):s=0 if i%2 else 4
 if c is None:return f'<c r="{q}" s="{s}"/>'
 if isinstance(c,(int,float)):return f'<c r="{q}" s="{s}"><v>{c}</v></c>'
 if c.startswith('='):return f'<c r="{q}" s="{s}"><f>{escape(c[1:])}</f></c>'
 return f'<c r="{q}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(c)}</t></is></c>'
def sheet(name,title,note,headers,rows,widths,lock=1,height=26):
 assert len(headers)==len(widths)
 n=len(rows)+3;y=col(len(headers));merge=col(min(len(headers),7));span=col(lock+1)+'4'
 b=[f'<dimension ref="A1:{y}{n}"/><sheetViews><sheetView showGridLines="0" zoomScale="85" workbookViewId="0"><pane xSplit="{lock}" ySplit="3" topLeftCell="{span}" activePane="bottomRight" state="frozen"/><selection pane="bottomRight" activeCell="{span}" sqref="{span}"/></sheetView></sheetViews><sheetFormatPr defaultRowHeight="19"/><cols>']
 for i,v in enumerate(widths,1):b.append(f'<col min="{i}" max="{i}" width="{v}" customWidth="1"/>')
 b+=['</cols><sheetData>']
 for i,values in enumerate([[(f'E10-M1  /  ST1      {title}',1)],[(note,2)],[(v,3)for v in headers],*rows],1):
  if i>=3:assert len(values)==len(headers),(name,i)
  h=36 if i==1 else 52 if i==2 else 40 if i==3 else height
  b.append(f'<row r="{i}" ht="{h}" customHeight="1">'+''.join(cell(col(j)+str(i),i,a)for j,a in enumerate(values,1))+'</row>')
 b.append(f'</sheetData><autoFilter ref="A3:{y}{n}"/><mergeCells count="2"><mergeCell ref="A1:{merge}1"/><mergeCell ref="A2:{merge}2"/></mergeCells><pageMargins left="0.3" right="0.3" top="0.4" bottom="0.4" header="0.15" footer="0.15"/><pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/></worksheet>')
 sheets.append((name,asxml(f'<worksheet xmlns="{ns}"><sheetPr><tabColor rgb="FF00706B"/><pageSetUpPr fitToPage="1"/></sheetPr>',''.join(b))))
def save():
 def rels(rs):
  return asxml('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',''.join(f'<Relationship Id="rId{i}" Type="{rel}/{k}" Target="{p}"/>'for i,(k,p)in enumerate(rs,1))+'</Relationships>')
 book=asxml(f'<workbook xmlns="{ns}" xmlns:r="{rel}">','<bookViews><workbookView activeTab="0"/></bookViews><sheets>'+''.join(f'<sheet name={quoteattr(n)} sheetId="{i}" r:id="rId{i}"/>'for i,(n,s)in enumerate(sheets,1))+'</sheets><calcPr calcId="191029" fullCalcOnLoad="1" forceFullCalc="1" calcMode="auto"/></workbook>')
 ss=[('worksheet',f'worksheets/sheet{i}.xml')for i in range(1,len(sheets)+1)]
 t=asxml('<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">','<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'+''.join(f'<Override PartName="/xl/{p}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.{k}+xml"/>'for k,p in [('sheet.main','workbook.xml'),('styles','styles.xml'),*ss])+'</Types>')
 with ZipFile(F,'w',ZIP_DEFLATED,compresslevel=6)as zipf:
  for path,s in [('[Content_Types].xml',t),('_rels/.rels',rels([('officeDocument','xl/workbook.xml')])),('xl/workbook.xml',book),('xl/_rels/workbook.xml.rels',rels([*ss,('styles','styles.xml')])),('xl/styles.xml',style)]+[('xl/'+p,doc) for (_,p),(_,doc)in zip(ss,sheets)]:
   ET.fromstring(s);zipf.writestr(path,s.encode())
 print('workbook',F.name,F.stat().st_size,len(sheets),sha(F))
def tbl(n):return rows(tables/(n+'.csv'))
def key(n,*a):return {tuple(x[y] for y in a):x for x in tbl(n)}
def ratio(v,style=13):return (float(v)/100,style)
def pct(v,direction=-1):
 n=float(v)*direction
 return ratio(v,12 if n>=0.10 else 7 if n>=0.02 else 6 if n<0 else 13)
def integer(n):return int(n)
def rnd(v):return round(float(v),4)
def dt(v):
 if not v:return '待计时'
 return ratio(v,6 if float(v)>102 else 13)
def build(final):
 desc={r['module']:r['name'] for r in rows(meta/'tools.csv')}
 results=key('mean','cfg','method')
 md=key('methods','method')
 timeinfo=key('clock_summary','cfg','method') if final else {}
 ti=lambda c,n:dt(timeinfo.get((c,n),{}).get('ratio_pct'))
 action={'H':'短历史，每 bin 反馈','S':'优先复核，需邻块','F':'帧内占比较高','V':'LB 强，RA 片间反向','R':'跨配置，需参考标签','M':'LB 较强，RA 不稳','X':'需运动场和亮度','P':'无新增参考图访问','A':'接近零，观察范围','K':'RA 幅值有集中收益','G':'RA 无稳定节码','C0':'仅在线偏置'}
 ii=[]
 for n in codes[1:]:
  m0=md[n,];lb=results['LB',n];ra=results['RA',n]
  ii.append([(n,5),desc[n],pct(lb['bd_611_pct']),pct(ra['bd_611_pct']),ti('LB',n),ti('RA',n),lb['won_points']+'/8',ra['won_points']+'/8',integer(m0['tables']),integer(m0['cells_i8_B']),action[n]])
 sheet('独立收益','单项独立应用于重训练 Current','LB_HIGH 32 帧、RA_HIGH 33 帧。BQMall 与 Johnny 四点等权，6∶1∶1 BD-rate 负值节码。计时基准为 100%。权值列只计有符号表项。',['代号','独立信息来源','LB 四点','RA 四点','LB 解码','RA 解码','LB 节码点','RA 节码点','加性表数','权值 B','观察与限制'],ii,[10,24,15,15,15,15,13,13,11,13,27],2)
 choices=tbl('shortlist')
 scope={'2':'跳过标志','20':'块划分 0＋1','13':'幅值'}
 ii=[]
 for r in choices:
  c=r['cfg'];n=r['method'];i=desc[r['source']]
  ii.append([c,(n,5),i,scope[r['scope']],int(r['dev_rank']),ratio(r['dev_save_pct']),pct(r['val_bd611_pct']),pct(r['C']),pct(r['E']),ti(c,n),r['val_wins']+'/8',ratio(r['val_local_pct']),ratio(r['val_save_pct']),int(r['weight_B'])])
 sheet('定向验证','筛选后重新推进整数区间，逐项独立解码','每种配置按开发集排名冻结前六。开发、同宽和整流节省是正值有利，四点 BD-rate 是负值有利。两个验证片名均未参与本轮筛选。',['配置','冻结版本','信息来源','启用范围','开发名次','开发节省','验证 BD','BQMall BD','Johnny BD','解码比','节码点','同宽节省','整流节省','权值 B'],ii,[9,17,23,17,11,14,14,14,14,14,11,14,14,11],2)
 fam=key('families','cfg','method','family')
 for cfg in ('LB','RA'):
  ii=[]
  for g in [0,1,20,*range(2,20)]:
   rr=[str(g),names[g]if g<20 else ('划分小计',5)]
   for n in codes[1:]:
    a=[fam[cfg,n,str(j)]for j in ([0,1] if g==20 else [g])]
    rr.append(pct(sum(float(k['local_pct'])for k in a),1) if sum(int(k['applied'])for k in a) else '—')
   ii.append(rr)
  sheet(cfg+'语法族',cfg+'    同一区间宽度下的逐族贡献','正数节码，橙色增码。每个点除以 Current 总计费位数，8 点等权。横线代表无激活。20 是 0、1 的小计。此表不等于独立四点 BD-rate。',['族','名称',*codes[1:]],ii,[8,23]+[13]*12,2,23)
 bd=['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']
 ii=[]
 for r in tbl('mean'):ii.append([r['cfg'],(r['method'],5),r['source'],int(r['scope']),*[pct(r[x])for x in bd],pct(r['C_BQMall']),pct(r['E_Johnny']),int(r['won_points']),ti(r['cfg'],r['method'])])
 sheet('配置均值','所有版本    四点 BD-rate','各分量分别积分。先算每片的 BD-rate，再按两个片名等权。域 −1 为来源的完整可用范围，其他域表示单独限制目标语法。',['配置','版本','来源','域','Y','U','V','6∶1∶1','BQMall','Johnny','节码点 / 8','解码比'],ii,[10,17,10,9,15,15,15,15,15,15,13,15],2)
 ii=[]
 for r in tbl('curves'):ii.append([r['cfg'],(r['method'],5),r['seq'],int(r['measured_points']),*[pct(r[x])for x in bd],int(r['won_pts']),r['status']])
 sheet('逐片四点','72 条相对同窗 Current 的四点曲线','四点 QP 为 22、27、32、37，按各分量共同质量区间计算。完整的候选和参考码率、PSNR 见逐点表。',['配置','版本','片名','有效 QP','Y','U','V','6∶1∶1','节码点','状态'],ii,[10,18,15,14,16,16,16,16,11,16],2)
 ii=[]
 for r in tbl('points'):
  ii.append([r['cfg'],(r['method'],5),r['seq'],int(r['qp']),int(r['start']),int(r['frames']),*[rnd(r[k+'_rate_kbps'])for k in ('anchor','test')],pct(r['delta_pct']),*[rnd(r['test_psnr_'+c+'_db'])for c in 'yuv'],int(r['anchor_bits']),int(r['test_bits']),int(r['signal']),int(r['md5']),r['marker']])
 sheet('逐点','288 个候选点    固定决策、整数码流重写、原生解码','单点 ΔR 负值节码。PSNR 与 Current 相同。码率含 SPS 等开销，去除校验 SEI，单位 kb/s。通过数为独立解码 MD5 匹配帧数。',['配置','版本','片名','QP','起点','帧数','Current','候选','ΔR','Y dB','U dB','V dB','参考 bit','候选 bit','头部增量 bit','通过数','SPS'],ii,[9,17,14,8,9,8,15,15,14,12,12,12,14,14,13,11,12],3,22)
 ii=[]
 for r in sorted(tbl('families'),key=lambda t:(t['cfg'],codes.index(t['method']),int(t['family']))):
  hits=int(r['applied']);reg=int(r['regular'])
  ii.append([r['cfg'],(r['method'],5),int(r['family']),r['syntax'],pct(r['local_pct'],1),ratio(r['price_pct']),ratio(r['I_pct']),ratio(r['inter_pct']),ratio(r['BQMall']),ratio(r['Johnny']),int(r['positive']),reg,hits,ratio(100*hits/reg) if reg else '—',int(r['row_changes']),int(r['act_changes']),rnd(r['bits_per_kbin'])])
 sheet('逐族详情','12 来源 × 20 语法族 × 2 配置','正值节省。同宽固定 Current 入口区间，随路径包含前序变化。I 与帧间用整窗分母。每千位列按该族全部常规 bin 加权。',['配置','版本','族','语法','同宽','随路径','I 分量','帧间分量','BQMall','Johnny','同宽正点','常规 bin','激活 bin','族内激活','概率行变','区间变','bit/千位'],ii,[9,11,9,22,14,14,14,14,14,14,11,13,13,14,13,13,12],4,22)
 ii=[]
 for r in tbl('reconcile'):
  ii.append([r['cfg'],(r['method'],5),r['seq'],*[ratio(r[k+'_pct'])for k in ('local','carry','end','head','I','inter')],pct(r['actual_pct'],1)])
 sheet('整流对账','同宽费用、路径影响与实际流量','正值节省。整流节省等于同宽＋区间传播＋终止等余差−头部，也等于 I＋帧间−头部。各序列按 QP 等权。',['配置','版本','片名','同宽','区间传播','终止等余差','头部开销','I 图像','帧间图像','整流节省'],ii,[9,17,16,15,15,16,15,15,15,16],2,22)
 ii=[]
 for r in tbl('work'):
  a=md[r['method'],]
  ii.append([r['cfg'],(r['method'],5),int(a['tables']),int(a['cells_i8_B']),int(a['operands']),ratio(r['coverage_pct']),*[rnd(r[k])for k in ('tests_per_bin','weights_per_bin','tests_per_active','weights_per_active')],int(r['max_tests']),int(r['max_weights']),int(a['family_B'])+int(a['odds_B'])+int(a['routes_B'])])
 sheet('模型开销','加性权值与地址计算','每 bin 列以全部常规 bin 为分母，仅计地址判断和权值查表。未含启用、原始 CABAC、映射运算与参考数据。公共表、代码和访存另计。',['配置','版本','表数','权值 B','地址条件','激活率','判断/bin','查权值/bin','判断/激活','查权值/激活','最多判断','最多权值','公共表 B'],ii,[9,17,9,12,12,13,13,14,14,14,11,11,13],2,23)
 if final:
  ii=[]
  for r in sorted(tbl('clock_summary'),key=lambda w:(w['cfg'],['Current','off',*[t['method']for t in tbl('methods')]].index(w['method']))):
   ii.append([r['cfg'],(r['method'],5),dt(r['ratio_pct']),dt(r['C_pct']),dt(r['E_pct']),dt(r['lo_round_pct']),dt(r['hi_round_pct']),dt(r['worst_pct']),r['worst'],rnd(r['cpu']),rnd(r['ref_cpu']),rnd(int(r['peak_kib'])/1024)])
  sheet('解码计时','同核交替计时    CPU 秒','预热后四轮，每点取进程 CPU 中位数再求和作比。原始 Current 为 100%，off 仅核验回退。与微小差异比较时请同时看四轮范围。',['配置','版本','时间比','BQMall','Johnny','轮最低','轮最高','最坏点比','最坏点','候选秒','基准秒','RSS MiB'],ii,[10,17,16,16,16,16,16,16,32,13,13,13],2,24)
  ii=[]
  for r in tbl('access'):
   ii.append([r['cfg'],(r['method'],5),int(r['bins']),*[rnd(r[v])for v in ('edge_segments_k','freq_k','ref_pixel_k','moved_pixel_k','motion_k','label_k','label_cu_writes_k')],int(r['state_B'])])
  sheet('读取与写入','新增逻辑访问    每千常规 bin','单独观测，全部帧 MD5 检查。参考亮度按算法取样计，位移读取已含在参考亮度内。标签写列为 CU 写入调用。独立观察版未参与计时。',['配置','版本','常规 bin','边界段','频带调用','亮度取样','其中配准','运动项','读标签','写标签 CU','状态 B'],ii,[10,17,16,13,13,14,14,14,14,14,11],2,23)
 ii=[]
 for r in tbl('dev_rank'):
  ii.append([r['cfg'],int(r['rank']),(r['method'],5 if int(r['selected'])else 4),int(r['scope']),int(r['points']),int(r['positive']),ratio(r['avg']),ratio(r['worst_title']),'是'if r['stable']=='1'else '否','入选'if r['selected']=='1'else ''])
 sheet('开发排序','每配置 228 个待筛目标','按实际计费位数节省，正值有利。两片均值分别为正并且至多一个点未节码的组合优先。未入选者只保留开发记录。',['配置','名次','组合','域','点数','正点','平均节省','最弱片名','稳定条件','冻结'],ii,[10,9,19,10,10,10,15,15,13,12],3,22)
 ii=[[r['role'],r['config'],r['seq'],r['case'],int(r['start']),int(r['frames']),int(r['qp']),int(r['ip']),r['kind']]for r in tbl('cases')]
 sheet('样本','拟合、开发和验证的边界','fit 32 点，dev 7 点，test 16 点。Johnny 其他位置参与拟合。所有验证窗口均有 M1 研究使用史。选型前已锁定验证窗口。',['角色','配置','片名','编号','起点','帧数','QP','IP','历史来源'],ii,[10,9,23,38,9,8,8,8,23],2,22)
 ii=[[r['method'],r['configs'],int(r['id']),int(r['scope']),r['sps'],r['startup']]for r in tbl('methods')]
 sheet('宏与身份','TypeDef.h    独立 ST1 源码','旧三组选组宏为 0。宏 ST1 为 0 且 SCOPE 为 −1 可回退。正式对照为未修改的 Current。LB 与 RA 共用同一组参数。',['方法','验证配置','ST1','SCOPE','SPS','启动标识'],ii,[17,14,10,11,12,71],1)
if __name__=='__main__':
 final='--draft'not in sys.argv
 build(final)
 if not final:F=lab/'preview.xlsx'
 save()
