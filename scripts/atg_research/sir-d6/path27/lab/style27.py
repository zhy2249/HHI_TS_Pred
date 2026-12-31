from twentyseven import r27 as root,sha
out=root/'release'
from xml.sax.saxutils import escape,quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
from itertools import groupby
import os
F=out/'SIR-D6-27.xlsx'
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
 for i,values in enumerate([[(f'HHI    /    SIR-D6-27 · 冻结复核      {title}',1)],[(note,2)],[(v,3)for v in headers],*rows],1):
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
