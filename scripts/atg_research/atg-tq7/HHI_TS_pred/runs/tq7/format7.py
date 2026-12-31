from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;U=F.parents[1];doc=U/'docs/experiments/atg_tq7';output=U.parent/'TQ7.pdf'
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['P6'])/'runs/sir_c_notes/report.typ').read_text().split('#page(header:none')[0]
front=front.replace('跨事件整数状态与码长保护','量化字分层与重建几何').replace('SIR-C','TQ7').replace('跨事件余量与模型选择','整数反量化与闭环验证').replace('理论推导','实验报告').replace('12.9pt','11.7pt').replace('size:10.7pt','size:9.7pt').replace('size:12pt','size:11pt').replace('inset:6.4pt','inset:5.4pt')
front+=r'''
#page(header:none,footer:none)[
#v(6pt)
#text(size:11.4pt,fill:teal,weight:"bold")[TQ7   /   统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.21]
#v(8pt)
#line(length:100%,stroke:1pt+teal)
#v(25pt)
#text(size:25pt,weight:"bold")[量化字分层与重建几何]
#v(7pt)
#text(size:13pt,fill:teal)[有限计算预算下，哪些量化信息值得保留到重建？]
#v(23pt)
#block(inset:14pt,radius:4pt,width:100%,fill:rgb("#e6f3ef"))[
#text(size:13.3pt,weight:"bold")[阶段判断　保留重训练 Current]
#v(8pt)
C2 的亮度平均略有退化，综合节省主要来自 RaceHorsesC 的 V 分量。N1 在单点实测中有局部价值，逐样本计算量使其不适合当前预算。两者均不建议进入正式全帧试验。
]
#v(14pt)
#let card(tag,num,body)=block(inset:12pt,width:100%,radius:3pt,fill:rgb("#f1f5f8"))[
#text(fill:teal,size:9.5pt,weight:"bold")[#tag]
#v(6pt)
#text(size:19pt,weight:"bold")[#num]
#v(5pt)
#text(size:10pt)[#body]]
#grid(columns:(1fr,1fr),gutter:11pt,
card("C2　原分辨率三帧四点","−0.0321%","两片等权 6∶1∶1 BD-rate。负值为节码，含版本和参数集费用。"),
card("N1　32 帧固定量化字","0.1738%","局部等效节省估计。正值为改善，未计闭环决策和参考传播。"))
#v(20pt)
#text(size:12.5pt,weight:"bold")[C2 原生 BD-rate   /   分量与综合]
#v(7pt)
#let lane(title,v)=grid(columns:(32mm,1fr,23mm),gutter:7pt,align:horizon,
text(size:10pt)[#title],box(width:100%,height:7pt)[
#place(left+horizon,dx:50%,line(length:11pt,angle:90deg,stroke:0.6pt+navy))
#place(left+horizon,dx:if v < 0  { (50+v*94)*1% } else {50%},rect(fill:if v < 0 {teal} else {rgb("#bd572b")},width:calc.abs(v)*94%,height:6pt,stroke:none))
],align(right,text(size:9.5pt)[#if v > 0 [+]#v%]))
#lane("亮度 Y",0.0262)
#v(8pt)
#lane("色度 U",0.0249)
#v(8pt)
#lane("色度 V",-0.4389)
#v(8pt)
#lane("加权",-0.0321)
#v(14pt)
#text(size:9.4pt,fill:teal)[← 节码 #h(1fr) 相同码率 #h(1fr) 增码 →]
#v(1fr)
#line(length:100%,stroke:.6pt+light)
#text(size:9.3pt)[先读第 15、16、18 节了解决策。第 2～5 节给出 N1，第 11～13 节给出 C2。]
#v(5pt)
#text(size:9pt,fill:teal)[LB_HIGH　/　QP 22、27、32、37　/　RaceHorsesC 与 FourPeople　/　无正式全帧结果]
]
'''
def cv(md):
 text=md.read_text()
 t=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=text,text=True,capture_output=True,check=True)
 if t.stderr:print(md.name,t.stderr[:180])
 s=re.sub(r'^<[^<>]+>\n','',t.stdout,flags=re.M)
 return s.replace('dot.circle','⊙')
files=sorted(doc.glob('[0-9]*.md'))
content=front+''.join('\n#pagebreak(weak:true)\n'+cv(q)for q in files)
(F/'report.typ').write_text(content)
try:typst.compile(str(F/'report.typ'),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
except Exception as e:print(getattr(e,'diagnostic',str(e))[:950]);raise
a=pdf.open(output)
for i,p in enumerate(a):
 blk=[b for b in p.get_text('blocks')if 42<b[1]<795]
 bad=[(int(b[2]),b[4][:18])for b in blk if b[2]>551 or b[0]<40]
 print(i+1,len(p.get_text()),blk[0][4][:13]if blk else None,round(max([b[3]for b in blk]+[0])),bad)
 if i in [0,2,5,8,15,17]:p.get_pixmap(matrix=pdf.Matrix(1.1,1.1)).save(str(F/f'page{i+1}.png'))
print(len(files),len(a),len(a.get_toc()))
