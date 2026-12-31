from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq13';output=F/'TQ13.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','块内状态与重建集合').replace('TQ7','TQ13').replace('整数反量化与闭环验证','单 TU 隐式恢复与整数格点').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.5pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','1.00em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front=front.replace('2026.12.21','2026.12.22')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11pt,fill:teal,weight:"bold")[TQ13    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(20pt)
#text(size:24pt,weight:"bold")[单个变换块内的隐式信息传递]
#v(7pt)
#text(size:18pt,weight:"bold")[DQ 状态转移与重建集合的联合设计]
#v(8pt)
#text(size:11pt,fill:teal)[能否让量化路径自己决定下一项可用的重建精度？]
#v(20pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13pt,weight:"bold")[消除新增的跨块依赖，仍缺少稳定节码证据]
#v(5pt)
#text(size:11pt)[T32 在四个三帧点的滤波前局部等效节省为 0.1034%。仅用原终态选择已有 0.0975%。新增状态贡献小，长窗代理复核出现退化。建议保留重训练 Current。]]
#v(20pt)
#text(size:12.6pt,weight:"bold")[可选重建集合与表达代价]
#v(5pt)
#text(size:10pt)[四点等权的局部等效节省，正值为改善。橙线标记研究参照 0.20%。]
#v(10pt)
#let row(a,y,c)=grid(columns:(40mm,1fr,21mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],
block(width:100%,height:14pt,fill:rgb("#f1f5f7"))[
#place(left+top,dy:2pt,rect(width:y*280%,height:10pt,fill:c,stroke:none))
#place(left+top,dx:56%,dy:-2pt,line(length:18pt,angle:90deg,stroke:0.8pt+rgb("#c66c38")))],
align(right,text(size:10pt)[#str(y)%]))
#row("单一附加尺度",0.0674,blue)
#v(10pt)
#row("原四态选择",0.0975,blue)
#v(10pt)
#row("T32 联合选择",0.1034,teal)
#v(10pt)
#row("免费任选，仅供诊断",0.3304,rgb("#98b2c2"))
#v(21pt)
#block(inset:11pt,fill:rgb("#f0f4f7"),width:100%)[
#grid(columns:(1fr,15pt,1fr,15pt,1fr),align:horizon,
[八态 #linebreak() #text(size:10pt)[块内一般位置]],[→],
[六类 #linebreak() #text(size:10pt)[剩最后一项]],[→],
[三种答案 #linebreak() #text(size:10pt)[读完幅值后]])]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[82 条 Lean 命题　·　390625 条共享规则　·　26 个长窗的独立数值核查]
#v(4pt)
#text(size:9.5pt)[不叠加 W1。仅使用存档数值，不含新编解码、实际 BD-rate 或整机时间。]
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
