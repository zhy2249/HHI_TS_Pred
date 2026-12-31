from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq15';output=F/'TQ15.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','同价联合表示与互补重建').replace('TQ7','TQ15').replace('整数反量化与闭环验证','等价类和选择代价').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.5pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','1.03em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front=front.replace('2026.12.21','2026.12.22')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11pt,fill:teal,weight:"bold")[TQ15    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(20pt)
#text(size:24pt,weight:"bold")[同一后继状态下的近价联合表示]
#v(7pt)
#text(size:17.5pt,weight:"bold")[如何让一对重建相互补充]
#v(9pt)
#text(size:11.3pt,fill:teal)[四状态 DQ　/　原符号共享与付费分支　/　单个 TU 内完成]
#v(20pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13pt,weight:"bold")[同价可以构造，难点在于为选择付费]
#v(5pt)
#text(size:11pt)[明确传一位的双分支在 26 窗得到 0.00551% 的局部等效节省，改用最终误差复核时为 −0.00829%。复用符号免去了信令，原符号的失真代价却限制了可以利用的自由度。]]
#v(18pt)
#text(size:12.6pt,weight:"bold")[旧字价差越小，可选重建还剩多少价值？]
#v(5pt)
#text(size:10pt)[同一 DQ 出口。六个 LB 三帧点等权，按原入口失真和分数位计。竖线为 0.20%。]
#v(10pt)
#let row(a,y,c)=grid(columns:(40mm,1fr,21mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],
block(width:100%,height:14pt,fill:rgb("#f1f5f7"))[
#place(left+top,dy:2pt,rect(width:y*380%,height:10pt,fill:c,stroke:none))
#place(left+top,dx:76%,dy:-2pt,line(length:18pt,angle:90deg,stroke:0.8pt+rgb("#c66c38")))],
align(right,text(size:10pt)[#str(y)%]))
#row("不限价差",0.11871,rgb("#8aaabb"))
#v(10pt)
#row("价差不超过 1 位",0.02421,blue)
#v(10pt)
#row("价差不超过 ¼ 位",0.00702,teal)
#v(10pt)
#row("价差为零",0.00009,teal)
#v(20pt)
#block(inset:11pt,fill:rgb("#f0f4f7"),width:100%)[
#grid(columns:(1fr,15pt,1fr,15pt,1fr),align:horizon,
[固定后继 #linebreak() #text(size:10pt)[保留原路径]],[→],
[构造互补重建 #linebreak() #text(size:10pt)[显式或隐式]],[→],
[计价复核 #linebreak() #text(size:10pt)[扣除原有价值]])]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[55 条 Lean 命题　·　32,729 对旧候选　·　26 个历史长窗　·　41 张复算表]
#v(4pt)
#text(size:9.5pt)[仅分析存档和数学原型，没有运行实际编解码器、重放码流或测整机时间。]
]
'''
def cv(md):
 t=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=md.read_text(),text=True,capture_output=True,check=True)
 if t.stderr:print(md.name,t.stderr[:160])
 s=re.sub(r'^<[^<>]+>\n','',t.stdout,flags=re.M)
 return s.replace('dot.circle','⊙').replace('parallel u parallel','norm(u)').replace('parallel B u parallel','norm(B u)').replace('parallel B^top sigma parallel','norm(B^top sigma)')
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
