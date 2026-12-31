from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq11';output=F/'TQ11.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','稀疏支撑与联合幅值表示').replace('TQ7','TQ11').replace('整数反量化与闭环验证','联合符号与读取时序').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.2pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','0.96em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front=front.replace('2026.12.21','2026.12.22')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11pt,fill:teal,weight:"bold")[TQ11    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(20pt)
#text(size:24pt,weight:"bold")[稀疏系数支撑与联合幅值表示]
#v(6pt)
#text(size:19pt,weight:"bold")[变换系数的分组、定价与恢复]
#v(9pt)
#text(size:12pt,fill:teal)[在完整保留原量化字的条件下，联合组织能带来多少价值？]
#v(18pt)
#block(width:100%,inset:13pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13pt,weight:"bold")[R4 有节码潜力，跨内容表现和复杂度仍待验证]
#v(5pt)
#text(size:10.9pt)[主候选在 8 个留出点的名义节省为 0.218%。按片名互换训练和测试后，R4 为 0.189%，表量更大的 R6 为 0.205%。保持原价格时，联合打包本身不降低理想码长。]]
#v(16pt)
#text(size:12pt,weight:"bold")[同一候选在不同口径下的表现]
#v(5pt)
#text(size:9.7pt)[名义节省，逐窗等权，含每窗 24 bit 预留。竖线为研究目标 0.20%。]
#v(11pt)
#let tile(a,y,z)=grid(columns:(34mm,1fr,22mm),align:horizon,gutter:6pt,text(size:10pt)[#a],
block(width:100%,height:22pt,fill:rgb("#f1f5f7"))[
#place(left+top,dy:2pt,rect(width:y*320%,height:8pt,fill:teal,stroke:none))
#place(left+top,dy:12pt,rect(width:z*320%,height:8pt,fill:blue,stroke:none))
#place(left+horizon,dx:64%,line(length:26pt,angle:90deg,stroke:0.7pt+rgb("#b85f23")))],
align(right,text(size:9.7pt)[#str(y)% #linebreak() #str(z)%]))
#tile("七片，含拟合",0.2486,0.2836)
#v(9pt)
#tile("两片留出",0.2176,0.2367)
#v(9pt)
#tile("互换训练",0.1893,0.2055)
#v(9pt)
#tile("三个异位片段",0.1904,0.2127)
#v(8pt)
#text(size:10pt,weight:"bold",fill:teal)[上行 R4，22 表]#h(16pt)#text(size:10pt,weight:"bold",fill:blue)[下行 R6，32 表]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10.2pt,weight:"bold",fill:teal)[89 条 Lean 命题　·　40 个 LB 长窗　·　24052305 个原始条件回答]
#v(4pt)
#text(size:9.5pt)[历史数值分析和独立数学原型。无新编解码、码流重放、BD-rate 或整机耗时。]
]
'''
def cv(md):
 t=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=md.read_text(),text=True,capture_output=True,check=True)
 if t.stderr:print(md.name,t.stderr[:160])
 s=re.sub(r'^<[^<>]+>\n','',t.stdout,flags=re.M)
 return s.replace('dot.circle','⊙')
from charts import extras,base
front+=base
files=sorted(doc.glob('[0-9]*.md'));assert len(files)==20
content=front+''.join('\n#pagebreak(weak:true)\n'+cv(q)+extras.get(int(q.name[:2]),'') for q in files)
(F/'report.typ').write_text(content)
try:typst.compile(str(F/'report.typ'),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
except Exception as e:print(getattr(e,'diagnostic',str(e))[:860]);raise
a=pdf.open(output)
for i,p in enumerate(a):
 blk=[b for b in p.get_text('blocks')if 42<b[1]<795]
 bad=[(int(b[2]),b[4][:18])for b in blk if b[2]>551 or b[0]<40]
 print(i+1,len(p.get_text()),blk[0][4][:12].strip()if blk else None,round(max([b[3]for b in blk]+[0])),bad)
 if i in [0,3,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]:p.get_pixmap(matrix=pdf.Matrix(1,1)).save(str(F/f'page{i+1}.png'))
print(len(files),len(a),len(a.get_toc()))
