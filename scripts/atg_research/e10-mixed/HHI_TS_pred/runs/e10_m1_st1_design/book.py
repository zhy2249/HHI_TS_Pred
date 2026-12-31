from study import *
from xml.sax.saxutils import escape,quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
from itertools import groupby
import os
F=O/'E10-M1-ST1.xlsx'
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
 for i,values in enumerate([[(f'E10-M1  /  ST1      {title}',1)],[(note,2)],[(v,3)for v in headers],*rows],1):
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
 hs=read(A/'A0_standalone_review.csv');allowed=read(S/'allowed.csv')
 summary=[];history=[];concrete=[];results=[];timings=[];res=[]
 for t in trials[1:]:
  r=len(summary)+4;sym=t['module']
  def avg(cfg):
   def s(k):return f"""SUMIFS('逐片录入'!${k}$4:${k}$51,'逐片录入'!$A$4:$A$51,$A{r},'逐片录入'!$B$4:$B$51,"{cfg}")"""
   return (f'=IF({s("H")}=2,{s("G")}/2,"")',12)
  def timeagg(cfg):
   def s(k,case):return f"""SUMIFS('解码计时'!${k}$4:${k}$211,'解码计时'!$A$4:$A$211,{case},'解码计时'!$B$4:$B$211,"{cfg}")"""
   ref='"ST1_00_ref"';m=f'$A{r}'
   return (f'=IF(AND({s("J",m)}=8,{s("J",ref)}=8),{s("I",m)}/{s("I",ref)},"")',7)
  summary.append([(t['run'],5),t['name'],t['stage'],avg('LB'),avg('RA'),timeagg('LB'),timeagg('RA'),t['cost']])
  concrete.append([t['id'],(sym,5),t['name'],t['inputs'],t['exclude'],t['cost'],t['scope'],t['macro'],t['sps'],t['identity']])
  res.append([(t['run'],5),t['name'],t['cost'],*[(None,8)for _ in range(8)]])
  for cfg in ['LB','RA']:
   for seq in ['BQMall','Johnny']:
    j=len(results)+4
    results.append([t['run'],cfg,seq,*[(None,6)for k in range(3)],(f'=IF(COUNT(D{j}:F{j})=3,(6*D{j}+E{j}+F{j})/8,"")',12),(f'=IF(COUNT(D{j}:F{j})=3,1,0)',11),(None,8)])
 hnames={'H':'常规历史','S':'空间几何','F':'邻块频域','M':'运动与配准差异','V':'参考亮度','R':'参考结构','P':'语法路径','A':'状态与历史误差','K':'系数进度'}
 for k in hnames:
  def y(c):
   found,=[r for r in hs if r['cohort']==c and r['method']==k]
   return float(found['bd_611_pct'])/100
  history.append([(k,5),hnames[k],(y('C'),7),(y('E'),7),(y('CE'),12),(y('BQMall+Johnny'),7),{'M':'含运动场和配准像素，并非纯运动场。','A':'含历史误差，本轮单独划界。','S':'含尺寸及可分割性，本轮分开。'}.get(k,'旧条件树与新单项的实现不同。')])
 sheet('独立收益','独立工具相对重训练 Current 的验证表','每行仅启用一项。ST1 尚未实测。BD-rate 为负表示节码，解码时间 100% 为 Current。录入两片的完整曲线及逐点时间后自动显示。',['方法','单项技术','顺序','LB 6∶1∶1','RA 6∶1∶1','LB 解码比','RA 解码比','规范性负担'],summary,[20,23,11,16,16,16,16,45],1,38)
 sheet('历史参照','旧 E10-A0 独立模型   /   LB_HIGH 32 帧','历史固定路径整数重写和原生解码。七片为 C 四片和 E 三片按片名等权。末列两片取 BQMall、Johnny。旧数据不得作为 ST1 成绩。',['A0','原有方向','Class C','Class E','七片等权','同窗两片','边界'],history,[11,24,16,16,17,18,46],1,35)
 sheet('独立边界','12 个独立编解码工具   /   拟议身份','正式参考 ST1_00_ref 为未修改的重训练 Current。每项分别接入。01～12 均待实现和查重，编号不适用于旧三组选组宏。',['ID','代号','方向','可用信息','隔离要求','资源成本','适用','新宏值','拟议 SPS','建议启动标识'],concrete,[9,10,23,40,40,41,14,10,13,34],2,53)
 sheet('逐片录入','各工具直接对 Current 的四点 BD-rate','在黄色栏填通过验证的 Y/U/V BD-rate，例如 -0.15%。单点码率不能填入。三项填齐后自动计算 6∶1∶1。缺测留空。',['运行名','配置','片名','Y','U','V','6∶1∶1','录齐','来源或未测原因'],results,[22,14,19,15,15,15,18,11,36],1,26)
 for row in read(S/'schedule.csv'):
  i=len(timings)+4
  timings.append([row['run'],row['config'][:2],row['sequence'],int(row['qp']),*[(None,8)]*4,(f'=IF(AND(COUNT(E{i}:H{i})=4,MIN(E{i}:H{i})>0),MEDIAN(E{i}:H{i}),"")',11),(f'=IF(ISNUMBER(I{i}),1,0)',11)])
 sheet('解码计时','同机、同核、预热后四轮交替计时','填真实 CPU 秒。各点先取中位数，再按配置计算 8 点秒数合计之比。预热、编译、重写或采集耗时不可混入。',['运行名','配置','片名','QP','轮次 1','轮次 2','轮次 3','轮次 4','中位秒数','录齐'],timings,[23,12,19,10,14,14,14,14,17,10],1)
 sheet('规范性代价','每个独立工具的资源核算','只计相对 Current 新增的资源。读取量按每千常规 bin 记，写明取样或字节。核验数据来源和关闭回退后再填提案建议。',['运行名','独立技术','需检验的实现负担','固定字节','状态 B/子流','缓存 B/图','像素读取','运动读取','最坏查表数','串行依赖','判断与边界'],res,[20,25,38,14,15,15,14,14,15,24,37],1,44)
 matrix=[[x['run'],x['config'],x['sequence'],int(x['start']),int(x['frames']),int(x['stride']),int(x['qp']),int(x['ip']),x['current_sha256']]for x in read(S/'schedule.csv')]
 sheet('测试窗口','验证计划   /   16 条 Current + 192 条独立候选','每项都在相同 16 个窗口点与 Current 直接比较。第一批 01～07 有 112 个新增点。末列仅为归档参考流的指纹。',['方法','配置','片名','起点','帧数','步长','QP','IP','Current SHA-256'],matrix,[20,15,19,10,10,10,9,9,72],1,34)
 rows=[[q['run'],q['source'],q['field'],q['origin'],q['locations'].split(' ')[0],len(q['locations'].split(' '))]for q in allowed]
 sheet('字段追溯','单项可用字段   /   交付版本定位','g 为原组号，L 为 E10Models.inl 行号，b 为地址位。详细定位见 allowed.csv。出现次数不能代替收益。C0 不使用静态表。',['运行名','方向','字段','来源','首个位置','静态出现数'],rows,[24,14,25,22,24,18],1,26)
 save()
if __name__=='__main__':make()
