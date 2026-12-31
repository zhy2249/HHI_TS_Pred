from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq10';output=F/'TQ10.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','可恢复表示与低频变换基').replace('TQ7','TQ10').replace('整数反量化与闭环验证','低频变换基与联合补偿').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.2pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','0.96em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front=front.replace('2026.12.21','2026.12.22')
front+=r'''
#page(header:none,footer:none)[
#v(7pt)
#text(size:11pt,weight:"bold",fill:teal)[TQ10    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(23pt)
#text(size:24pt,weight:"bold")[可恢复表示自由度]
#v(4pt)
#text(size:23pt,weight:"bold")[与低频变换基设计]
#v(9pt)
#text(size:12.4pt,fill:teal)[当量化字承担变换选择时，能保留多少有价值的第二选择？]
#v(18pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13.2pt,weight:"bold")[保留 Current，暂不推荐接入 X2]
#v(6pt)
#text(size:11pt)[单看备选数量，会忽略原先最便宜的表示也可能变贵。将两种代价一起约束后，主候选仅有微弱局部改善，按滤波后误差复核时方向反转。]]
#v(20pt)
#text(size:12pt,weight:"bold")[八个 LB 留出点　/　局部等效节省]
#v(5pt)
#text(size:9.7pt)[正值代表改善。相同有限价格模型下，按完整参考窗口码量归一。]
#v(10pt)
#let metric(name,y,c)=grid(columns:(48mm,1fr,26mm),gutter:5pt,align:horizon,
text(size:10pt)[#name],block(width:100%,height:12pt,fill:rgb("#f3f7fa"))[
#place(left+horizon,dx:18%,line(angle:90deg,length:16pt,stroke:0.65pt+navy))
#place(left+horizon,dx:if y < 0 {(18+y*820)*1%} else {18%},rect(fill:c,width:calc.abs(y)*820%,height:9pt,stroke:none))],align(right,text(size:10.6pt,weight:"bold",fill:c)[#y%]))
#metric("免费逐块选择两套基",0.09478,blue)
#v(10pt)
#metric("四出口共享表上界",0.01097,teal)
#v(10pt)
#metric("冻结候选 X2",0.00481,teal)
#v(10pt)
#metric("原路径选择后换滤波投影",-0.01640,rgb("#ad542a"))
#v(13pt)
#text(size:10pt)[第一行假定逐块选择无须传递。第二行限定每个出口只使用一套跨块共享的旋转。最后一行固定 X2 的选择，换用旧滤波后误差估算。]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[62 条 Lean 命题　·　401902 个历史亮度块　·　两套独立价格计算]
#v(3pt)
#text(size:9.5pt)[数学推导及旧数据复算。没有新编解码、BD-rate 或耗时测量。]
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
