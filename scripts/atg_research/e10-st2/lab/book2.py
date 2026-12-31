from study2 import *
from xml.sax.saxutils import escape,quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
from itertools import groupby
import os
F=root/'ST2-results.xlsx'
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
 for i,values in enumerate([[(f'H H I   /   ST2      {title}',1)],[(note,2)],[(v,3)for v in headers],*rows],1):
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
def blocks(title,cfg,mat,live):
 a=[];b=[]
 for g in range(20):
  rec=[mat[cfg,str(g),n]for n in 'HSPF']
  def row(keys,fn):
   return [g,caption(g)]+[fn(x[k])if x['support']=='active'else '无输入'for k in keys for x in rec]
  a.append(row(['solo_bd_611_pct','marg_bd_611_pct'],effect))
  if live:b.append(row(['solo_cpu_pct','marg_cpu_pct'],clock))
 header=['族','目标语法',*[n+' 独立'for n in 'HSPF'],*[n+' 增量'for n in 'HSPF']]
 widths=[7,19]+[14]*8
 sheet(cfg+'收益',title+'   /   信息来源 × 目标语法族','6∶1∶1 BD-rate，负值节码，绿色 ≤−0.05%，蓝色 ≤−0.01%，橙色增码。独立对 Current，增量对缺少对应来源的重训三源。无输入时码流仍含标识，见逐项明细。',header,a,widths,2,25)
 if live:sheet(cfg+'解码',title+'   /   分族解码时间比','100% 为对应参考。独立对 Current，增量对三源。单族每点一次，按 8 点 CPU 秒合计取比，含共同实验框架。微小差异易受系统波动影响。',header,b,widths,2,25)
def make(live):
 mat=ix(read('matrix'if live else'draft'),'cfg','scope','source')
 dd=ix(read('direct'),'cfg','scope','model','reference')
 ww=ix(read('work'),'cfg','scope','model')
 tt=ix(read('clock_summary'),'cfg','scope','model')if live else {}
 solo=lambda c,g,n:clock(tt.get((c,str(g),n),{}).get('ratio_pct'))
 short=[]
 for c in ('LB','RA'):
  for n in 'HSPF':
   t=mat[c,'-1',n]
   short.append([c,(n,5),source_cn[n],effect(t['solo_bd_611_pct']),effect(t['marg_bd_611_pct']),t['other3'],clock(t.get('solo_cpu_pct')),clock(t.get('marg_cpu_pct')),int(t['solo_bank_B']),int(float(t['marg_bank_B'])),qfloat(t['solo_tests_per_bin']),qfloat(t['marg_tests_per_bin']),int(t['solo_wins']),int(t['marg_wins'])])
  v=dd[c,'-1','HSPF','Current'];w=ww[c,'-1','HSPF']
  short.append([c,('HSPF',11),'四源联合',effect(v['bd_611_pct']),'—','—',solo(c,-1,'HSPF'),'—',int(w['bank_B']),'—',qfloat(w['tests_per_bin']),'—',int(v['wins']),'—'])
 sheet('总览','非时域单项与联合训练    /    全部 20 族','BQMall 与 Johnny 等权，LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37。BD-rate 负值节码。增量从标明的三源模型到 HSPF 直接积分。时间以 100% 为对照。',['配置','来源','完整范围','独立 BD','增量 BD','增量基准','独立解码','增量解码','模型 B','净增 B','判断/位','净增判断/位','独立胜点','增量胜点'],short,[9,12,20,14,14,12,14,14,12,11,12,14,11,11],3,30)
 for cfg,n in [('LB',32),('RA',33)]:blocks(cfg+'_HIGH   '+str(n)+' 帧',cfg,mat,live)
 parts=[r for r in mat.values()if int(r['scope'])>=0]
 rec=[]
 for a in parts:
  rec.append([a['cfg'],int(a['scope']),a['source'],caption(a['scope']),a['other3'],effect(a['solo_bd_611_pct']),effect(a['marg_bd_611_pct']),clock(a.get('solo_cpu_pct')),clock(a.get('marg_cpu_pct')),int(a['solo_wins']),int(a['marg_wins']),pct(a['coverage_pct']),effect(a['solo_header_free611']),int(a['context_wins']),effect(a['context_best']),effect(a['context_worst']),'有预测'if a['support']=='active'else '无输入'])
 sheet('逐项明细','160 项    /    收益、开销和背景变化','独立列含标识，去标识仅诊断。单项胜点和增量胜点各 8 点。背景胜数统计其他三个来源的 8 种子集，最佳与最差列均为该来源加入后的直接 BD-rate。',['配置','族','源','目标','三源基准','独立 BD','增量 BD','独立解码','增量解码','独立胜点','增量胜点','族内激活','去标识独立','背景胜数','背景最佳','背景最差','输入'],rec,[8,7,8,19,12,14,14,14,14,10,10,13,14,10,14,14,12],4,23)
 a=[]
 for t in mat.values():
  a.append([t['cfg'],int(t['scope']),t['source'],caption(t['scope']),*[qfloat(t[b+k])for k in ('tests_per_bin','nodes_per_bin','bank_B','tree_count','tests_worst')for b in ('solo_','marg_')],int(t['scope_bins']),int(t['active'])])
 sheet('计算与模型','每个常规 bin 的平均判断与模型节点读取','净值均为四源减对应三源。节点记录含树头、分支和叶子。模型 B 只含树节点；索引、公共表和状态见资源全表。最坏净值为两模型上限之差。'.replace('；','。'),['配置','族','源','语法','平均判断','净增判断','平均读节点','净增读节点','模型 B','净增 B','树数','净增树','最坏判断','上限之差','族内 bin','单项激活'],a,[9,8,8,19]+[12]*10+[15,14],4,22)
 a=[]
 for t in mat.values():
  a.append([t['cfg'],int(t['scope']),t['source'],caption(t['scope']),*[qfloat(t[b+k])for k in ('history_k','edges_k','cbf_k','band_k','P_modes_k') for b in ('solo_','marg_')]])
 sheet('信息采集','每千个常规 bin 的新增工作量','每两列为单独使用与加到另外三源的差。S 和 F 共用边界遍历，仍各有残差或频带处理。限制评分族不会自动省掉节点采集。',['配置','族','源','语法','历史更新','净增历史','边界段','净增边界','残差调用','净增残差','频带调用','净增频带','模式判定','净增模式'],a,[9,8,8,19]+[13]*10,4,22)
 a=[]
 for e in read('direct'):
  a.append([e['cfg'],int(e['scope']),e['model'],e['reference'],caption(e['scope']),*[effect(e[k])for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','C611','E611','header_free611']],int(e['wins']),int(e['ties']),effect(e['worst_pct'])])
 sheet('直接对照','四点 BD-rate    /    798 个同配置比较','先对两片分别计算四点 BD-rate，分量和 6∶1∶1 各自等权平均。族 −1 代表全范围。最后一列为 8 个单 QP 码率变化的最大值。',['配置','族','候选','参考','语法','Y','U','V','6∶1∶1','BQMall','Johnny','去标识','胜点','平点','最差 ΔR'],a,[8,7,11,12,19]+[14]*7+[8,8,14],4,22)
 a=[[e['cfg'],int(e['scope']),e['model'],e['reference'],e['seq'],caption(e['scope']),*[effect(e[k])for k in led.BD],effect(e['header_free611']),int(e['wins']),e['status']]for e in read('curves')]
 sheet('逐片四点','1,596 条逐片直接曲线','相同帧区间和参考路径。六个双源子集的分族流做算术逆解复核，其余候选另有原生解码。',['配置','族','候选','参考','序列','语法','Y','U','V','6∶1∶1','去标识','胜点','状态'],a,[8,7,12,12,15,18]+[14]*5+[9,14],4,20)
 a=[[e['cfg'],int(e['scope']),e['source'],caption(e['scope']),e['base'],e['joint'],*[effect(e[k])for k in [*led.BD,'C611','E611']]]for e in read('backgrounds')]
 sheet('八种背景','每项来源加入其他来源不同组合后的直接结果','在每种背景下，目标语法范围相同，重新拟合候选与对应父模型。空背景为 Current。8 种背景各自的结果不能相加。',['配置','族','加入','语法','父模型','候选','Y','U','V','6∶1∶1','BQMall','Johnny'],a,[8,7,9,18,13,12]+[14]*6,4,22)
 a=[]
 for e in read('work'):
  a.append([e['cfg'],int(e['scope']),e['model'],caption(e['scope']),pct(e['coverage_pct']),qfloat(e['tests_per_bin']),qfloat(e['tests_per_active']),qfloat(e['nodes_per_bin']),int(e['tests_worst']),int(e['peak_observed']),int(e['bank_B']),int(e['index_B']),int(e['shared_B']),int(e['active_model_B']),int(e['state_B']),solo(e['cfg'],e['scope'],e['model'])])
 sheet('资源全表','15 个来源组合    /    630 个配置与范围','索引和公共表按逻辑数据计算。完整研究解码器内置全部身份。状态按本机每个算术路径的结构体计，不含栈临时量。双源没有独立配对计时。',['配置','族','组合','语法','覆盖率','判断/bin','判断/激活','节点/bin','判断上限','观察峰值','树 B','索引 B','公共 B','有效合计 B','状态 B','时间比'],a,[9,8,11,18]+[12]*12,4,22)
 if live:
  a=[[q['cfg'],int(q['scope']),q['model'],caption(q['scope']),*[clock(q[k])for k in ['ratio_pct','C_pct','E_pct','round_low_pct','round_high_pct','worst_pct']],q['worst'],qfloat(q['cpu']),qfloat(q['ref_cpu']),qfloat(int(q['peak_kib'])/1024)]for q in read('clock_summary')]
  sheet('解码计时','同核解码 CPU 比值    /    各版本相对 Current','全范围各点交替四轮取中位数，关闭回退两轮，单族每点一轮。每配置 8 点合计秒数之比。单族计时宜看趋势。',['配置','族','模型','语法','时间比','BQMall','Johnny','整轮最低','整轮最高','最慢点比','最慢点','CPU 秒','参考秒','RSS MiB'],a,[9,7,11,18]+[14]*6+[33,12,12,12],4,22)
 a=[[t['cfg'],int(t['scope']),t['model'],t['seq'],int(t['qp']),int(t['start']),int(t['frames']),int(t['ref_bits']),int(t['bits']),int(t['signal_bits']),qfloat(t['anchor_rate_kbps']),qfloat(t['test_rate_kbps']),effect(t['delta_pct']),*[qfloat(t['test_psnr_'+v+'_db'])for v in 'yuv'],t['marker'],t['validity']]for t in read('points')]
 sheet('逐点码率','原始 Current 与候选的真实计费码量','ΔR 为该点相对 Current 的变化。码率为 kb/s，含 SPS 和防竞争，剔除哈希 SEI。已保持相同 PSNR，单位 dB。native MD5 表示原生解码复核。',['配置','族','模型','序列','QP','起点','帧数','Current bit','候选 bit','标识 bit','Current','候选 kb/s','ΔR','Y','U','V','SPS','复核层次'],a,[8,7,11,14,7,8,8,14,14,11,14,14,14,12,12,12,11,18],4,20)
 a=[[t['cfg'],int(t['scope']),t['model'],t['reference'],t['seq'],int(t['qp']),int(t['anchor_bits']),int(t['test_bits']),effect(t['rate_delta_pct']),*[effect(t[k])for k in led.BD]]for t in read('qp')]
 sheet('逐点替换','逐片逐 QP 单点替换诊断','ΔR 为该点实际码率变化。末四列只将该 QP 的参考点换成候选，其他三个点保留参考，按四点重算。四项结果不相加。',['配置','族','候选','参考','片名','QP','参考 bit','候选 bit','ΔR','替换 Y','替换 U','替换 V','替换 6∶1∶1'],a,[8,7,11,12,14,8,14,14]+[15]*5,4,20)
 a=[[r['model'],int(r['family']),caption(r['family']),int(r['trees']),int(r['leaves']),int(r['tests']),int(r['equalities']),int(r['max_checks']),int(r['bank_B']),int(r['variables']),r['ids']] for r in read('banks')]
 sheet('冻结模型','每种特征组合和语法族的规则结构','节点内比较类型可为等值或有序切分，数值从拟合样本学习。模型列为树头、内部节点和叶的合计。字段号见信息定义页。',['模型','族','语法','树','叶','判断节点','等值判断','最大判断','模型 B','变量数','变量编号'],a,[10,7,18,8,8,12,12,12,12,12,62],3,32)
 a=[[int(r['id']),r['source'],r['feature'],int(r['banks']),r['solo_families']] for r in read('fields')]
 sheet('信息定义','100 项基础量和派生变量','common 为当前上下文及原始行。每棵树的根必须使用所选信息。末列仅统计该来源单独训练后实际使用过此字段的族。',['字段','来源','名称','使用的模型数','单独训练时的族编号'],a,[12,14,30,18,62],2,21)
 a=[[int(r['family']),caption(r['family']),r['context'],int(r['first']),int(r['last']),int(r['count'])]for r in read('syntax')]
 sheet('语法编号','20 族与 1,362 个 Context','统计目标按当前常规事件的 Context 归族。旁路和终止不计入常规事件。',['语法族','名称','上下文集合','首 ID','尾 ID','数量'],a,[13,20,40,12,12,12],2,22)
 a=[[t['role'],t['config'],t['seq'],t['case'],int(t['start']),int(t['frames']),int(t['qp']),int(t['ip']),t['kind']]for t in read('cases')]
 sheet('样本划分','32 个拟合点、7 个开发点、16 个验证点','Johnny 在其他位置参与拟合。验证窗口参与过历史研究，不能称作全新片名盲测。RA 的 Johnny 为补充 E 类。',['角色','配置','片名','编号','起点','帧数','QP','IP','历史来源'],a,[10,9,22,38,9,8,8,8,23],2,22)
if __name__=='__main__':
 live='--draft'not in sys.argv
 if not live:F=lab/'preview.xlsx'
 make(live)
 save()
