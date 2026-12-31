from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq12';output=F/'TQ12.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','跨变换块的符号隐式传递').replace('TQ7','TQ12').replace('整数反量化与闭环验证','固定概率与量化路径选择').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.5pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','1.00em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front=front.replace('2026.12.21','2026.12.22')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11pt,fill:teal,weight:"bold")[TQ12    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(20pt)
#text(size:24pt,weight:"bold")[跨变换块的符号隐式传递]
#v(6pt)
#text(size:19pt,weight:"bold")[从可恢复条件推导量化路径选择]
#v(10pt)
#text(size:11.4pt,fill:teal)[固定重训练 Current 的概率模型，能否少传一部分系数正负号？]
#v(21pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13pt,weight:"bold")[六个短窗中接近 0.20%，首帧贡献约 96%]
#v(5pt)
#text(size:11pt)[四终态 B12 独立节省 0.1961%，扩大路径池后达到 0.2110%。计入一次符号修复地址，扩大路径池的结果降到 0.1967%。尚未证明实际 BD-rate 与 2% 复杂度目标能够同时达到。]]
#v(19pt)
#text(size:12.3pt,weight:"bold")[多保留量化选择，能多省多少？]
#v(5pt)
#text(size:9.8pt)[同池无约束择优后再计算增量。局部等效节省，正数越大越好。竖线标出 0.20%。]
#v(13pt)
#let tile(a,y,z)=grid(columns:(34mm,1fr,22mm),align:horizon,gutter:6pt,text(size:10pt)[#a],
block(width:100%,height:22pt,fill:rgb("#f1f5f7"))[
#place(left+top,dy:2pt,rect(width:y*320%,height:8pt,fill:teal,stroke:none))
#place(left+top,dy:12pt,rect(width:z*320%,height:8pt,fill:blue,stroke:none))
#place(left+horizon,dx:64%,line(length:26pt,angle:90deg,stroke:0.7pt+rgb("#b85f23")))],
align(right,text(size:9.7pt)[#str(y)% #linebreak() #str(z)%]))
#tile("B12　四终态",0.1961,0.1825)
#v(11pt)
#tile("P4　再留四条",0.2043,0.1904)
#v(11pt)
#tile("D12　扩展池",0.2110,0.1967)
#v(10pt)
#text(size:10pt,weight:"bold",fill:teal)[上行  冻结历史入口]#h(15pt)#text(size:10pt,weight:"bold",fill:blue)[下行  启用帧预留一次符号纠错地址]
#v(25pt)
#grid(columns:(1fr,14pt,1fr,14pt,1fr),align:horizon,
block(inset:8pt,width:100%,fill:rgb("#f1f5f7"))[选量化路径],[→],
block(inset:8pt,width:100%,fill:rgb("#f1f5f7"))[更新 12 位状态],[→],
block(inset:8pt,width:100%,fill:rgb("#f1f5f7"))[恢复正负号])
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[83 条 Lean 命题　·　22776 个已定价亮度块　·　26 个长窗的覆盖检查]
#v(4pt)
#text(size:9.5pt)[仅分析既有数值记录。未训练概率，未执行实际编解码或码流重放。]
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
