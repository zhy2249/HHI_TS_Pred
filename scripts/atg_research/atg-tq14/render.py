from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq14';output=F/'TQ14.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','同出口联合支撑量化').replace('TQ7','TQ14').replace('整数反量化与闭环验证','量化路径和支撑集合').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.5pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','1.00em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front=front.replace('2026.12.21','2026.12.22')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11pt,fill:teal,weight:"bold")[TQ14    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(20pt)
#text(size:24pt,weight:"bold")[同一后继状态下的联合支撑量化]
#v(7pt)
#text(size:17.5pt,weight:"bold")[零与非零换位、数量变化和联合调幅]
#v(9pt)
#text(size:11.3pt,fill:teal)[限定在单个 TU 内，支撑变化能给现有 DQ 增加多少价值？]
#v(20pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13pt,weight:"bold")[允许改变非零数有价值，代价集中在保持同一出口]
#v(5pt)
#text(size:11pt)[旧候选限在同一系数组并保持出口时，六点局部节省 0.0682%。固定非零数后只剩 0.0203%。新表示尚未证明能在 2% 额外复杂度内稳定获得 0.20% 的独立节码收益。]]
#v(18pt)
#text(size:12.6pt,weight:"bold")[旧候选还能省下多少？]
#v(5pt)
#text(size:10pt)[六个 LB 三帧点等权，按原入口失真和分数位计。竖线标记 0.20%。]
#v(10pt)
#let row(a,y,c)=grid(columns:(40mm,1fr,21mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],
block(width:100%,height:14pt,fill:rgb("#f1f5f7"))[
#place(left+top,dy:2pt,rect(width:y*380%,height:10pt,fill:c,stroke:none))
#place(left+top,dx:76%,dy:-2pt,line(length:18pt,angle:90deg,stroke:0.8pt+rgb("#c66c38")))],
align(right,text(size:10pt)[#str(y)%]))
#row("不限终态",0.2374,rgb("#8aaabb"))
#v(10pt)
#row("同一 TU 出口",0.1187,blue)
#v(10pt)
#row("再限同一系数组",0.0682,teal)
#v(10pt)
#row("再限非零数",0.0203,teal)
#v(20pt)
#block(inset:11pt,fill:rgb("#f0f4f7"),width:100%)[
#grid(columns:(1fr,15pt,1fr,15pt,1fr),align:horizon,
[两列校验 #linebreak() #text(size:10pt)[锁定出口]],[→],
[四个奇偶模式 #linebreak() #text(size:10pt)[组内联合选择]],[→],
[对照核算 #linebreak() #text(size:10pt)[扣除原有重选]])]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[102 条 Lean 命题　·　32729 对已匹配候选　·　26 个长窗的误差核验]
#v(4pt)
#text(size:9.5pt)[仅分析存档和数学原型，没有运行实际编解码器、重放码流或测整机时间。]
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
 if True:p.get_pixmap(matrix=pdf.Matrix(1,1)).save(str(F/f'page{i+1}.png'))
print(len(files),len(a),len(a.get_toc()))
