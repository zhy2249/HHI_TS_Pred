from analysis_ma import *
from xml.sax.saxutils import escape,quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
from itertools import groupby
import os
F=root/'MA1-results.xlsx'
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
 n=len(rows)+3;y=col(len(headers));merge=col(min(len(headers),9));span=col(lock+1)+'4'
 b=[f'<dimension ref="A1:{y}{n}"/><sheetViews><sheetView showGridLines="0" zoomScale="85" workbookViewId="0"><pane xSplit="{lock}" ySplit="3" topLeftCell="{span}" activePane="bottomRight" state="frozen"/><selection pane="bottomRight" activeCell="{span}" sqref="{span}"/></sheetView></sheetViews><sheetFormatPr defaultRowHeight="19"/><cols>']
 for i,v in enumerate(widths,1):b.append(f'<col min="{i}" max="{i}" width="{v}" customWidth="1"/>')
 b+=['</cols><sheetData>']
 for i,values in enumerate([[(f'H H I   /   MA1      {title}',1)],[(note,2)],[(v,3)for v in headers],*rows],1):
  if i>=3:assert len(values)==len(headers),(name,i)
  h=36 if i==1 else 55 if i==2 else 40 if i==3 else height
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
def pct(x,style=13):
 return (float(x)/100,style)if x not in ('',None)else '—'
def effect(x):
 q=float(x)
 return pct(q,12 if q<=-.05 else 7 if q<=-.01 else 6 if q>.0000001 else 13)
def clock(v):return pct(v,6 if v and float(v)>105 else 13)
def qfloat(x):return round(float(x),4)
def loss(x):
 q=float(x);return pct(q,6 if q>.05 else 7 if q>.005 else 12 if q<-.000001 else 13)
def impact(x):return '—'if x==''else effect(x)
def fill(live):
 load=lambda n:read(n if live else n+'_rd')
 bundles=load('bundles');q=ix(bundles,'cfg','run')
 r=[]
 for g in range(1,4):
  for i in [0,1,2,3,4,5,6,7]:
   n=label(g,i);a,b=q['LB',n],q['RA',n]
   r.append([G[g],(n,5 if not i else 4),description(g,i),effect(a['bd_611_pct']),effect(b['bd_611_pct']),clock(a['time_pct']),clock(b['time_pct']),pct(a['retained_pct']),pct(b['retained_pct']),int(a['eligible_tables']),int(a['table_B']),qfloat(a['reads_per_bin']),qfloat(b['reads_per_bin'])])
 sheet('组合总览','三组原始模型  /  冻结权值后的语法开关','BQMall 与 Johnny 等权。LB_HIGH 32 帧，RA_HIGH 33 帧。6∶1∶1 BD-rate 为负时节码。解码比以 Current 为 100%。保留率按原版收益幅度计算。',['原模型','版本','启用范围','LB BD','RA BD','LB 解码','RA 解码','LB 保留','RA 保留','表数','表项 B','LB 次/位','RA 次/位'],r,[15,12,32,14,14,14,14,13,13,9,12,11,11],3,26)
 fams=load('families');fi=ix(fams,'cfg','group','family')
 for c in ('LB','RA'):
  line=[]
  for j in range(20):
   s=[fi[c,str(g),str(j)]for g in (1,2,3)]
   line.append([j,titles[j],*[(effect if v=='solo_'else loss)(u[v+'bd_611_pct'])if int(u['eligible_tables'])else'无表' for v in ('solo_','loss_')for u in s]])
  sheet(c+'分族',c+'_HIGH   /   只开启和只关闭一个语法族','左侧三列为只开该族相对 Current，负值节码。右侧三列为只关该族相对完整原版，正值表示关掉后损失。无表的开销仅来自实验标识。',['族','语法','组1 只开','组2 只开','组3 只开','组1 关闭','组2 关闭','组3 关闭'],line,[9,23,16,16,16,16,16,16],2,27)
 rows0=[]
 for t in bundles:
  rows0.append([t['cfg'],t['run'],t['title'],effect(t['bd_611_pct']),effect(t['BQMall']),effect(t['Johnny']),loss(t['loss_vs_A8']),pct(t['retained_pct']),clock(t['time_pct']),clock(t['time_vs_A8']),int(t['wins']),qfloat(t['reads_per_bin']),qfloat(t['checks_per_bin'])])
 sheet('组合详情','48 行  /  原权值与完整模型直接对照','相对 A8 的变化直接按候选与原版曲线积分。独立收益和时间以 Current 为共同参考。查表与判断列只计评分地址及权值，不含观察、分派、反馈和概率映射。',['配置','代码','语法范围','对 Current','BQMall','Johnny','对 A8','保留率','解码比','时间对 A8','节码点','查表/位','判断/位'],rows0,[9,13,31,14,15,15,14,13,14,14,11,12,12],3,25)
 rows0=[]
 for t in fams:
  rows0.append([t['cfg'],int(t['group']),int(t['family']),t['syntax'],t['only'],effect(t['solo_bd_611_pct']),effect(t['solo_noheader']),t['without'],loss(t['loss_bd_611_pct']),effect(t['without_current']),clock(t['solo_cpu_pct']),clock(t['off_vs_A8_time']),int(t['eligible_tables']),int(t['table_B']),qfloat(t['reads_per_bin']),pct(t['coverage_pct'])])
 sheet('分族详情','120 行  /  单语法族消融','只开对 Current。只关对同组 A8，用正数表示移除开销。去标识是额外诊断。每点计时一轮，只用于识别较大变化。',['配置','组','族','语法','只开版本','只开 BD','去标识','只关版本','关闭损失','关后对 Current','只开解码','关后对 A8 时间','表数','表项 B','查表/位','激活率'],rows0,[9,7,7,21,14,14,14,14,14,16,14,16,10,10,12,13],4,22)
 bx=load('restricted');bxmap=ix(bx,'cfg','run')
 d=[]
 for g in indices:
  for i in extra(g):
   n=label(g,i);a,b=bxmap['LB',n],bxmap['RA',n]
   d.append([(n,5),description(g,i),effect(a['bd_611_pct']),effect(b['bd_611_pct']),loss(a['vs_original']),loss(b['vs_original']),clock(a['time_pct']),clock(b['time_pct']),int(a['free_cells']),int(a['constant_tables']),qfloat(a['checks_per_bin']),qfloat(b['checks_per_bin'])])
 sheet('受限重训','33 种来源组合、校准与按族选择','各组保留自己的原始分族、地址、阈值和量化。禁用地址位归入同一等价类，整数权值一致。B0 保留公共条件。W1 默认保留在线校准。不同组的 B 编号含义有差异。',['版本','允许的来源','LB BD','RA BD','LB 对 A8','RA 对 A8','LB 解码','RA 解码','自由单元上限','常量表','LB 判断/位','RA 判断/位'],d,[13,24,14,14,14,14,14,14,15,12,14,14],2,27)
 d=[]
 for t in bx:
  d.append([t['cfg'],t['run'],t['title'],effect(t['bd_611_pct']),effect(t['BQMall']),effect(t['Johnny']),loss(t['vs_original']),impact(t['vs_refit']),impact(t['vs_common']),clock(t['time_pct']),clock(t['time_vs_A8']),int(t['wins']),int(t['free_cells'])])
 sheet('受限对照','条件限制后的码率、时间与模型','G1、G2、G3 的完整重训参照分别为 B5、B8、B5。公共对照为各自 B0。B16～18 与 C0 另按用途单列。',['配置','代码','限定来源','对 Current','BQMall','Johnny','对原版','对重训','对公共','解码比','对 A8 时间','胜点','单元上限'],d,[8,13,24,14,14,14,14,14,14,14,14,10,13],3,24)
 z=[]
 for u in read('results'):
  z.append([u['cfg'],u['candidate'],u['ref'],u['usage'],*[effect(u[k]) for k in led.BD],effect(u['BQMall']),effect(u['Johnny']),int(u['wins']),int(u['ties']),effect(u['worst']),effect(u['noheader'])])
 sheet('全部对照','所有直接比较  /  两片等权','候选和参考按行标明。6∶1∶1 按各分量积分后加权。整个对照页均采用候选相对参考的符号，负数节码。',['配置','候选','参考','用途','Y','U','V','6∶1∶1','BQMall','Johnny','胜点','平点','最差 ΔR','去标识'],z,[9,14,14,20]+[14]*6+[9,9,14,14],3,22)
 z=[[r['cfg'],r['candidate'],r['ref'],r['seq'],*[effect(r[k])for k in led.BD],effect(r['noheader']),int(r['wins']),r['status']]for r in read('curves')]
 sheet('逐片四点','逐序列的四点曲线','所有对照使用相同片名、帧区间及 QP。每条曲线按公共质量区间积分。',['配置','候选','参考','片名','Y','U','V','6∶1∶1','去标识','胜点','完整性'],z,[9,13,13,15]+[15]*5+[10,14],3,21)
 if live:
  v=[[q['cfg'],q['method'],int(q['rounds']),clock(q['ratio_pct']),clock(q['vs_A8_pct']) if q['method']not in ('Current','off')else '—',clock(q['C_pct']),clock(q['E_pct']),clock(q['low_round_pct']),clock(q['high_round_pct']),clock(q['worst_pct']),q['worst'],qfloat(q['cpu']),qfloat(q['ref_cpu']),qfloat(int(q['peak_kib'])/1024)]for q in read('clock_summary')]
  sheet('解码时间','固定逻辑核  /  进程 CPU 秒','主候选四轮取中位数，其他单族及受限候选每点一轮。原始 Current 为 100%。组内时间比使用 A8 为基准。单次微小差异易受系统噪声影响。',['配置','代码','轮数','对 Current','对 A8','BQMall','Johnny','轮最低','轮最高','最差点比','最差工作点','CPU 秒','参考秒','RSS MiB'],v,[9,14,9]+[14]*7+[31,13,13,13],2,21)
 z=[[t['cfg'],t['run'],int(t['id']),t['title'],int(t['physical_tables']),int(t['eligible_tables']),int(t['table_B']),int(t['physical_weight_B']),int(t['free_cells']),int(t['packed_lower_B']),int(t['constant_tables']),pct(t['coverage_pct']),qfloat(t['reads_per_bin']),qfloat(t['checks_per_bin']),int(t['peak_tables'])]for t in read('work')]
 sheet('查表与存储','逻辑条件、表项和计算量','表项 B 是目标范围内的评分表。实体 B 是原始组的全部权值。紧凑下限只考虑独立单元与原位宽，不含索引、填充或代码。B18 理论上仅需校准。',['配置','方法','宏','范围','物理表数','启用表数','表项 B','实体 B','自由单元','紧凑下限 B','常量表','激活率','查表/位','判断/位','峰值表数'],z,[8,13,8,26,11,11,11,11,13,13,11,13,11,11,10],2,24)
 z=[[t['cfg'],t['run'],t['seq'],int(t['qp']),int(t['start']),int(t['frames']),int(t['ref_bits']),int(t['bits']),qfloat(t['anchor_rate_kbps']),qfloat(t['test_rate_kbps']),effect(t['delta_pct']),*[qfloat(t['test_psnr_'+c+'_db'])for c in 'yuv'],int(t['signal_bits']),t['sps']]for t in read('points')]
 sheet('实际码量','逐点码量和共同 PSNR','固定决策整数重写和原生解码。ΔR 为该点实际变化。计费含 SPS、对齐和防竞争，剔除校验 SEI，输出码率为 kb/s。',['配置','版本','片名','QP','起点','帧数','参考 bit','候选 bit','参考码率','候选码率','ΔR','Y dB','U dB','V dB','身份 bit','标识'],z,[9,14,14,7,9,8,15,15,13,13,14,11,11,11,10,12],3,20)
 z=[[t['cfg'],t['candidate'],t['ref'],t['seq'],int(t['qp']),effect(t['raw_delta_pct']),*[effect(t[k])for k in led.BD]]for t in read('qp')]
 sheet('逐点替换','各片单 QP 替换诊断','实际 ΔR 是同一点的码率差。其余四列将该 QP 代入参考曲线，其他三点仍用参考。不同 QP 不可直接相加。',['配置','候选','参考','片名','QP','实际 ΔR','替换 Y','替换 U','替换 V','替换 6∶1∶1'],z,[8,14,14,14,9,15,15,15,15,15],3,20)
 z=[[int(t['group']),int(t['code']),t['run'],t['title'],t['identity'],t['families'],t['stage']]for t in rows(meta/'protocol.csv')]
 sheet('宏与身份','MA1 版本目录','第一列为 JVET_BJUT_ATG_E10，第二列为 JVET_BJUT_ATG_MA1。A8 取 0，恢复对应原版。关闭全部工具用 0、0。',['原组','新宏','名称','条件或语法','SPS','启用族号','阶段'],z,[9,9,15,28,13,58,16],3,29)
 z=[[int(t['family']),titles[int(t['family'])],t['context'],int(t['first']),int(t['last']),int(t['count'])]for t in read('syntax')]
 sheet('语法族','20 个目标族与 1,362 个 Context','0 和 1 在 A1 中同时启用。O 与 D 编号分别表示只开和只关一族。',['族号','名称','上下文集合','首 ID','尾 ID','数量'],z,[11,21,39,12,12,12],2,21)
 z=[[t['role'],t['config'],t['seq'],t['case'],int(t['start']),int(t['frames']),int(t['qp']),int(t['ip']),t['kind']]for t in read('cases')]
 sheet('样本分区','训练 32 点、开发 7 点、验证 16 点','复用 M1 的分区和既有窗口。验证点属于历史使用过的样本。Johnny 其他时段参加训练。',['角色','配置','序列','片段编号','起点','帧数','QP','IP','历史来源'],z,[10,10,20,41,8,8,8,8,18],2,23)
if __name__=='__main__':
 live='--draft'not in sys.argv
 if not live:F=lab/'preview.xlsx'
 fill(live);save()
