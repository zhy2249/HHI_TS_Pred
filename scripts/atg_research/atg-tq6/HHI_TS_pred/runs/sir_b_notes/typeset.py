from pathlib import Path as P
import sys,re,subprocess
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent
U=F.parents[1]
doc=U/'docs/experiments/atg_sir_b'
output=U.parent/'SIR-B.pdf'
def synced(p,s):p.write_text(s)
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(F.parent/'atg_sir_shared/report.typ').read_text().split('#page(header:none')[0]
front=front.replace('预测、变换、量化与熵编码的共享表示','共享状态、区间选择与稳定收益条件').replace('SIR-A','SIR-B').replace('一次计算与条件决策','系数表示与条件预测').replace('归档分析','理论推导')
front+=r'''
#page(header:none,footer:none)[
#v(10pt)#text(size:11pt,fill:teal,weight:"bold")[SIR-B    /    统一信息表示与视频编码]#h(1fr)#text(size:9pt)[2026.12.21]
#v(10pt)#line(length:100%,stroke:0.8pt+teal)
#v(20pt)
#text(size:22pt,weight:"bold")[共享状态、区间选择与稳定收益条件]
#v(8pt)
#text(size:13.4pt,fill:teal)[从两道幅值门限推导可逆表示、整数限制和吞吐条件]
#v(20pt)
#block(inset:14pt,radius:3pt,width:100%,fill:rgb("#e7f3f1"))[
#text(size:12.4pt,weight:"bold")[一个三结果决定，同时回答四个问题]
#v(6pt)
本次幅值是否已经确定，奇偶何时可得，常规预算还剩多少，下一位置要保留什么。保留原联合概率可以合并处理，但没有直接节码收益。
]
#v(20pt)
#let cell(code,answer,tag)=block(width:100%,inset:10pt,radius:3pt,fill:rgb("#f0f4f8"))[
#text(size:19pt,weight:"bold",fill:blue)[#code]
#v(4pt)
#text(size:11pt,weight:"bold")[#answer]
#v(5pt)
#text(size:9.4pt)[#tag]]
#grid(columns:(1fr,1fr,1fr),gutter:9pt,cell("0","偶幅值结束","扣一单位预算"),cell("10","奇幅值结束","扣两单位预算"),cell("11","继续或进入余数","扣两单位预算"))
#v(20pt)
#text(size:12.5pt,fill:teal,weight:"bold")[两条独立的研究路径]
#v(7pt)
#text(size:11.2pt)[*实现效率*　显式显著性路径最多可由八次二元判断组织成四次联合提交。真正成本取决于边界生成、反馈、访存和未命中时的额外工作。]
#v(9pt)
#text(size:11.2pt)[*压缩效率*　即使更准确的条件概率存在，逐系数复位和取整也可能耗尽改善。理论优先研究跨事件保留小数余量。]
#v(21pt)
#line(length:100%,stroke:0.6pt+light)
#text(size:10.3pt,weight:"bold",fill:teal)[当前结论　尚无稳定净收益证明，保持理论阶段]
#v(1fr)
#text(size:9pt,fill:teal)[源码静态核对    /    条件定理与反例    /    无新增算法实验或性能测量]
]
'''
def convert(md):
    text=md.read_text()
    ret=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=text,text=True,capture_output=True,check=True)
    if ret.stderr:print(md.name,ret.stderr[:450])
    r=re.sub(r'^<[^<>]+>\n','',ret.stdout,flags=re.M)
    return r.replace('sect.big','⋂').replace('diameter','∅').replace('dot.circle','⊙').replace('times.circle','⊗').replace('plus.circle','⊕')
files=sorted(doc.glob('[0-9]*.md'))
source=front+''.join('\n#pagebreak(weak:true)\n'+convert(q) for q in files)
synced(F/'report.typ',source)
try:typst.compile(str(F/'report.typ'),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
except Exception as err:print(getattr(err,'diagnostic',str(err))[:1300]);raise
f=pdf.open(output)
print('documents',len(files),'pages',len(f),'bookmarks',len(f.get_toc()))
bad=[]
for i,pag in enumerate(f):
    a=[t for t in pag.get_text('blocks') if t[1]>40 and t[1]<796]
    over=[(round(t[2]),t[4][:30])for t in a if t[2]>555 or t[0]<38]
    if not a or over or '\ufffd'in pag.get_text():bad.append([i+1,over])
    print(i+1,len(pag.get_text()),a[0][4][:25]if a else '',round(max(t[3]for t in a))if a else '')
    pag.get_pixmap(matrix=pdf.Matrix(.88,.88)).save(str(F/f'page{i+1}.png'))
print('problems',bad)
