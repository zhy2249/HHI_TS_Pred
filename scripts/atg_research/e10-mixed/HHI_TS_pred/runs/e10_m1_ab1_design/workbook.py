from fields import *
from xml.sax.saxutils import escape,quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
from itertools import groupby
import os
F=P/'e10-mixed'/'E10-M1-AB1.xlsx'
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
styles=[sty(0,9),sty(1,2),sty(2,3),sty(3,4),sty(0,5),sty(4,6),sty(5,7,164,'right'),sty(6,8,164,'right'),sty(5,7,0,'right'),sty(0,9,0,'center'),sty(0,5,0,'center'),sty(6,8),sty(4,10,164,'right')]
style=asxml(f'<styleSheet xmlns="{ns}">','<numFmts count="1"><numFmt numFmtId="164" formatCode="0.0000%;[Red]-0.0000%;0.0000%"/></numFmts>'+f'<fonts count="{len(fonts)}">'+''.join(font(*v)for v in fonts)+'</fonts>'+f'<fills count="{len(fills)}">'+''.join(fill(v) for v in fills)+'</fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'+f'<cellXfs count="{len(styles)}">'+''.join(styles)+'</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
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
 for i,values in enumerate([[(f'E10-M1  /  AB1      {title}',1)],[(note,2)],[(v,3)for v in headers],*rows],1):
  if i>=3:assert len(values)==len(headers),(name,i)
  h=36 if i==1 else 45 if i==2 else 34 if i==3 else height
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
def make():
 methods=read(D/'methods.csv');pairs=read(D/'contrasts.csv');bits=read(D/'table_bits.csv');diags=read(D/'frozen_checks.csv');ts=read(R/'catalog.csv')
 rows=[
 ['第一步','现有模型依赖','冻结诊断','组 1、2、3 各 5、7、11 项。只读表值，按同类分数平均。正值代表去掉该项后多用的载荷。'],
 ['主推荐','模块贡献','12～25','14 版同一联合架构。先 12～19，再 20～25。15 对各缺项版，负值代表保留该模块节码。'],
 ['微调来源','旧版如何变成 M1','00～11','每组各自看采样、仅 LB 再拟合、混合训练与换位。6 份既有版本先核验，预计新增 96 个重写点。'],
 ['按需','组内与细分','26～47','拆组 1、组 2、校准、参考排列、配准。权值必须使用候选自己的反馈与校准状态。'],
 ['按需','单项价值','48～57','对比 12 号公共底座，判断单独加入的价值是否会被其他模块取代。'],
 ['录入','四点直接配对','逐片录入','在浅黄色区域填真实四点 Y/U/V BD-rate，输入示例 −0.15% 。蓝绿色栏自动计算 6∶1∶1。不要把单点码率变化填入。'],
 ['汇总','跨片判断','配对汇总','两片填齐才显示等权平均。LB 与 RA 独立列示。不要将多步 BD-rate 相加。蓝色、绿色区域为公式。'],
 ['输入','复核窗口','逐点计划','BQMall、Johnny。LB 各 32 帧，RA 各 33 帧。22、27、32、37。仅 00～25 共 416 个计划点。'],
 ['口径','已用历史材料','历史基准','复核已有输入。相同片名和旧位置已被观察过，不能当作独立盲测。无本轮实验结果。'],
 ['实现','位归属与掩码','地址位、删除掩码','冻结布局。对地址 a 保留 a AND (63 XOR 删除掩码)，所有同类项绑为同一权值，不能把字段设零代替重训。'],
 ['控制','编译与基准','版本表','00 为独立重训练 Current。ID 与实验宏分开。06 起均是待实现的提案，不得直接填入选组宏。'],
 ['预算','资源与签核','时间记录','同配置同核。四轮 CPU 秒逐点取中位数，再对同配置合计求比。缺点不补。位数、帧数和摘要另查验。']]
 sheet('阅读顺序','三组消融实验  ·  设计版 r1','阶段交付    /    仅设计与静态核验。黄色栏供录入，蓝绿色栏自动计算。各工作表可筛选。原始分量和计时以脚本记录为准。',['阶段','要回答的问题','工作表或编号','核验与解释'],[[(r[0],5),*r[1:]]for r in rows],[16,23,30,84],1,45)
 keys={'VRMG':'时域','PHSFAK':'非时域'}
 srcs=dict(B='公共底座与必要门控',P='当前语法路径和块形状',H='跨语法历史',S='当前图邻块结构和接触',F='邻块频域覆盖和填充',A='内部概率状态额外读出',K='当前系数编码进度',V='参考像素及同位置差异',R='参考图结构标签',M='运动场与配准',G='参考几何和相对质量',X='仅偏移取样',C='W1 在线校准')
 focus=[]
 for r in diags:
  g=r['group'];d=r['drop']
  focus.append([r['key'],g,(d,5),srcs[d],r['affected_tables'],r['removed_slots'],r['reference'],'关闭 Moment'if d=='C'else '同类分数平均',r['refit_control']+' / '+r['refit_minus']])
 sheet('模块对照','冻结诊断与重训配对','左侧为已交付模型的冻结诊断，最右栏为另一轮同构重训的完整版本对缺项版本。覆盖张数未按触发频率加权。',['诊断 ID','组','模块','信息来源','涉及表数','移除判断数','原版','冻结干预','重训版本对'],focus,[16,8,10,34,13,16,23,20,19],2,26)
 records=[]
 for d in diags:
  for t in ts:
   r=len(records)+4
   records.append([d['key'],d['reference'],t['config'],t['sequence'],int(t['qp']),(None,8),(None,8),(f'=IF(AND(COUNT(F{r}:G{r})=2,F{r}>0,G{r}>0),G{r}/F{r}-1,"")',7)])
 sheet('冻结诊断','载荷变化   /   23 项 × 16 点','录入相同熵子流范围的整数载荷位数。正值表示交付版依赖该模块。这里不报告 BD-rate。',['诊断 ID','原版','配置','片名','QP','完整载荷 bit','缺项载荷 bit','移除损失'],records,[14,22,13,21,10,20,20,19],2)
 curves=[]
 for p in pairs:
  for cfg in ['LB','RA']:
   for t in ['BQMall','Johnny']:
    r=len(curves)+4
    curves.append([p['pair'],cfg,t,p['candidate'],p['reference'],(None,6),(None,6),(None,6),(f'=IF(COUNT(F{r}:H{r})=3,(6*F{r}+G{r}+H{r})/8,"")',12),(f'=IF(COUNT(F{r}:H{r})=3,1,0)',11),p['effect']])
 def agg(r,c):
  end=len(curves)+3
  def fun(col):return f"""SUMIFS('逐片录入'!${col}$4:${col}${end},'逐片录入'!$A$4:$A${end},$B{r},'逐片录入'!$B$4:$B${end},"{c}")"""
  return (f'=IF({fun("J")}=2,{fun("I")}/2,"")',7)
 ag=[]
 for p in pairs:
  r=len(ag)+4
  ag.append([(p['stage'],5),p['pair'],p['candidate'],p['reference'],p['effect'],agg(r,'LB'),agg(r,'RA'),p['note']])
 sheet('配对汇总','直接对照   /   两片等权','只引用逐片录入页。候选对参考为负代表节码。去项试验以完整模型作候选，缺项模型作参考。已填两个片名后才显示。',['阶段','配对 ID','候选','参考','解释','LB  6∶1∶1','RA  6∶1∶1','边界'],ag,[9,20,25,24,41,16,16,32],2,34)
 sheet('逐片录入','各序列四点直接 BD-rate','每条记录只录入同片、同四点、同设置且通过重建核验的直接 BD-rate。黄色栏使用百分比，真实缺点留空。完整列 1 表示录齐。',['配对 ID','配置','片名','候选','参考','Y','U','V','6∶1∶1','完整','目的'],curves,[20,10,16,23,23,13,13,13,16,10,42],3,30)
 sheet('版本表','冻结对照与备选模型','ID 是实验编号。宏仅选择组号。06 起需要专用构建和独立身份。P2、P3、P4 按需选用。',['ID','阶段','运行名','拟议验证','地址或布局','训练','移除项','选组宏','SPS','历史编号','预期身份字段'],[[f"{int(x['id']):02d}",(x['stage'],5),x['run'],x['purpose'],x['addresses'],x['train'],x['remove'],x['macro'],x['sps'],x['existing'],x['identity']]for x in methods],[9,10,24,40,26,22,18,11,22,14,52],3,35)
 def rows0():
  for x in methods[:26]:
   for t in ts:
    yield [x['run'],t['config'],t['sequence'],int(t['start']),int(t['frames']),int(t['ip']),int(t['qp']),('存档待复核'if int(x['id'])<6 else'计划新增',5 if int(x['id'])<6 else 11),t['case'],t['source']]
 sheet('逐点计划','00～25   /   逐点清单','不含可选扩展及原生交叉抽查。所有记录采样步长 1。参考指纹为重训练 Current 对应原始码流 SHA-256。',['运行名','配置','序列','起帧','帧数','帧内周期','QP','来源','运行键','参考指纹'],list(rows0()),[25,11,18,11,10,15,10,20,39,71],1,33)
 timer=[]
 for x in methods[:26]:
  for t in ts:
   r=len(timer)+4
   timer.append([x['run'],t['config'],t['sequence'],int(t['qp']),*[(None,8)]*4,(f'=IF(AND(COUNT(E{r}:H{r})=4,MIN(E{r}:H{r})>0),MEDIAN(E{r}:H{r}),"")',7+4),(None,8),(None,8)])
 sheet('时间记录','真实 CPU 耗时   /   00～25','单位为秒，解码四轮正常非插桩程序。采集、重写、编译时间均不计入。只有独立原生编码才填写编码 CPU。',['运行名','配置','序列','QP','解码 1','解码 2','解码 3','解码 4','中位秒数','编码 CPU','备注'],timer,[23,11,18,10,12,12,12,12,15,16,33],2,24)
 old=read(R/'summary.csv')
 sheet('历史基准','E10-M1 原有档案   /   2026-12-20','只读参考。来自原有 summary.csv，非本轮新增实验。ref 对应 00，prod1/2/3 对应 01/02/03，old1 和 old3 为 04 和 05。',['配置','候选','参考','片数','Y','U','V','6∶1∶1'],[[x['config'],x['variant'],x['anchor'],int(x['n']),*[(float(x[k])/100,12)for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']]]for x in old],[21,19,19,12,18,18,18,18],1,24)
 sheet('地址位','静态映射   /   791 张评分表','读法示例    t131@VMX 表示该位依赖像素、运动与偏移采样。表号、位号从 0 开始。行号对应交付包 E10Models.inl。',['组','族','族内表号','数组','下标','源码行','换位','b0','b1','b2','b3','b4','b5'],[[int(m['group']),int(m['family']),int(m['local_table']),m['array'],int(m['array_index']),m['source_lines'],m['changed_bit'],*[m['b'+str(x)]for x in range(6)]]for m in bits],[8,8,13,16,9,17,9,16,16,16,16,16,16],3)
 rm=list('VRMGXPHSFAK')+['T','N']
 def bitdrop(m,s):return sum(1<<x for x in range(6) if set(m['b'+str(x)].split('@')[1])&set({'T':'VRMG','N':'PHSFAK'}.get(s,s)))
 sheet('删除掩码','逐表删除掩码   /   十进制','每项为 0 至 63，0 表示不影响地址，63 表示整表只剩一个常量。T 和 N 已对依赖集合取并集。多项组合用按位或。',['组','族','族内表号','数组','下标',*rm],[[int(m['group']),int(m['family']),int(m['local_table']),m['array'],int(m['array_index']),*[bitdrop(m,k) for k in rm]]for m in bits],[8,8,13,16,9]+[8]*len(rm),3)
 save()
if __name__=='__main__':make()
