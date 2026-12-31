from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq8';output=F/'TQ8.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','可恢复表示与变换、联合量化设计').replace('TQ7','TQ8').replace('整数反量化与闭环验证','四状态 DQ 与共同表示').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','12.4pt')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11.3pt,fill:teal,weight:"bold")[TQ8   /   统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.21]
#v(7pt)
#line(length:100%,stroke:1pt+teal)
#v(21pt)
#text(size:24pt,weight:"bold")[可恢复表示自由度]
#v(5pt)
#text(size:20pt,weight:"bold")[变换与联合量化设计]
#v(9pt)
#text(size:12.2pt,fill:teal)[两个状态汇合的量化字，能否替代额外的重建选择位？]
#v(16pt)
#block(inset:14pt,radius:4pt,width:100%,fill:rgb("#e6f3ef"))[
#text(size:13pt,weight:"bold")[保留两路 P2 作为数学候选]
#v(6pt)
#text(size:11pt)[在等位置价的受限模型中，保持共同分量，只改变两槽的差分间距，能够复用原位置选择。关键工作是让新的脉冲路径在合并前参与竞争。实际费用和复杂度尚未验证。]]
#v(15pt)
#text(size:12.4pt,weight:"bold")[六个三帧窗口中的收益分解]
#v(6pt)
#text(size:9.6pt)[单位为相对完整窗口码量的等效百分点。正数代表节省。]
#v(12pt)
#let lane(title,v,num)=grid(columns:(36mm,1fr,22mm),gutter:6pt,align:horizon,
text(size:10.7pt)[#title],box(width:100%,height:10pt)[
#place(left+horizon,dx:46%,line(length:13pt,angle:90deg,stroke:0.6pt+navy))
#place(left+horizon,dx:if v < 0 { (46+v*215)*1% } else {46%},rect(fill:if v < 0 {rgb("#bb5428")} else {teal},width:calc.abs(v)*215%,height:8pt,stroke:none))
],align(right,text(size:10.2pt)[#num]))
#lane("沿用旧模型赢家",-0.1922148,"−0.19221")
#v(11pt)
#lane("按新模型重新选择",0.2420855,"+0.24209")
#v(11pt)
#lane("相抵后的毛值",0.0498707,"+0.04987")
#v(11pt)
#lane("另扣每窗 24 bit",0.0321245,"+0.03212")
#v(17pt)
#text(size:10.8pt)[重选收回的部分先要抵消格点改动造成的损失。不能把第二行单独算作新方法的节码量。]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[41 条 Lean 命题　·　134510 条幅值向量穷举　·　837 帧历史长窗观测]
#v(5pt)
#text(size:9.4pt)[没有新编解码、码流重放、BD-rate 或耗时测量。建议先读第 12、15、17、18 节。]
]
'''
def cv(md):
 t=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=md.read_text(),text=True,capture_output=True,check=True)
 if t.stderr:print(md.name,t.stderr[:160])
 s=re.sub(r'^<[^<>]+>\n','',t.stdout,flags=re.M)
 return s.replace('dot.circle','⊙')
from figures import extras
front+=(F/'figures.txt').read_text()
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
 if i in [0,4,8,12,13,15,17,18,20]:p.get_pixmap(matrix=pdf.Matrix(1,1)).save(str(F/f'page{i+1}.png'))
print(len(files),len(a),len(a.get_toc()))
