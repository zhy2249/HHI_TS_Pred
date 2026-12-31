from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq9';output=F/'TQ9.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','依赖量化的候选、状态与重建集合').replace('TQ7','TQ9').replace('整数反量化与闭环验证','四状态依赖量化与路径价格').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.2pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','0.96em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11pt,weight:"bold",fill:teal)[TQ9    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.21]
#v(5pt)
#line(length:100%,stroke:1pt+teal)
#v(27pt)
#text(size:25pt,weight:"bold")[依赖量化的候选生成]
#v(5pt)
#text(size:22pt,weight:"bold")[状态转移与重建集合]
#v(10pt)
#text(size:12pt,fill:teal)[保留四个活动状态，何时能安全释放一位？]
#v(20pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13.2pt,weight:"bold")[新格点的收益没有通过跨口径核验]
#v(5pt)
#text(size:10.7pt)[末端可以复用一部分状态。普通变换上的小幅收益在更宽的真实误差投影上反转。旧路径重新选择有局部价值，尚无证据表明能在 2% 额外复杂度内持续节省 0.20% 码率。]]
#v(19pt)
#text(size:12pt,weight:"bold")[P8　旧格点的局部复核能省多少？]
#v(5pt)
#text(size:9.8pt)[六个三帧窗逐点等权。每个柱长以完整参考窗口的总比特计。]
#v(12pt)
#let bar(a,p,l,c)=grid(columns:(33mm,1fr,24mm),align:horizon,gutter:8pt,text(size:10pt)[#a],block(width:100%,height:10pt,fill:rgb("#eef3f6"))[#place(left,rect(height:10pt,width:p*100%,fill:c,stroke:none))],align(right,text(size:10.6pt,fill:c,weight:"bold")[#l]))
#bar("八条以内",0.83014,"0.20753%",blue)
#v(13pt)
#bar("其中首帧",0.79964,"0.19991%",teal)
#v(13pt)
#bar("后两帧合计",0.03048,"0.00762%",teal)
#v(15pt)
#text(size:10.5pt)[若每个改选动作多付 0.05 bit，复核的等效节省降至 0.19944%。这组数据不计入新格点的贡献。]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(5pt)
#text(size:10.3pt,weight:"bold",fill:teal)[58 条 Lean 命题　·　338924 条幅值序列　·　401902 个历史长窗变换块]
#v(4pt)
#text(size:9.6pt)[数学推导和历史档案复算。没有新编解码、码流重放、BD-rate 或实测耗时。]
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
