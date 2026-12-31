from pathlib import Path as P
import typst, pymupdf as pdf,pypandoc
import re,sys,os,subprocess
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=P(sys.argv[1])
output=P(sys.argv[2])
front=r'''
#set document(title:"TQ2 · 从等价表示到共享价差", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:10.8pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.65em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    从等价表示到共享价差 #h(1fr) TQ2    ·    2026.12.19
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    H8 独立阶段档案    /    历史轨迹复核 #h(1fr) #counter(page).display("1")])
#show heading: set text(fill:teal)
#show heading.where(level:1): set text(size:17pt,fill:navy)
#show heading.where(level:2): set text(size:12.7pt)
#show link: set text(fill:rgb("#155581"))
#show math.equation.where(block:true): set text(size:11pt)
#show math.equation.where(block:true): set block(above:0.62em,below:0.62em)
#set table(stroke:0.36pt+light,inset:4pt,fill:(_,j)=>if j==0 {rgb("#d5eeeb")} else if calc.rem(j,2)==0 {rgb("#f3f7fa")} else {white})
#show table: set text(size:8.9pt)
#show table: set par(justify:false,leading:0.5em)
#show raw: set text(font:("DejaVu Sans Mono","Noto Sans CJK SC"),size:8.35pt)
#page(header:none,footer:none)[
#v(15pt)
#text(fill:teal,size:11pt,weight:"bold")[TQ2   /   独立阶段档案] #h(1fr) #text(size:9pt)[2026.12.19]
#v(5pt)#line(length:100%,stroke:1.1pt+teal)
#v(24pt)
#text(size:25pt,weight:"bold")[从等价表示到共享价差]
#v(6pt)
#text(size:14pt,fill:teal)[H8 的数学依据、实现与短窗核验]
#v(28pt)
#block(width:100%,inset:14pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11.8pt,weight:"bold")[范围] \
固定编码决策和重建，改变划分、跳过、残差出现与最后非零位置的算术区间。下列数据不计入后续变换和量化研究。
]
#v(18pt)
#text(size:12pt,weight:"bold")[七片等权及类别平均] #h(1fr) #text(size:9pt)[相对重训练 Current，短窗固定路径重放]
#v(12pt)
#let bar(t,k,d)=grid(columns:(52pt,1fr),gutter:6pt,align:(left+horizon),text(size:10pt)[#t],stack(dir:ltr,spacing:5pt,rect(height:14pt,width:k*1pt,fill:teal,stroke:none),text(size:10pt,weight:"bold")[#d]))
#bar("Class C",170,"−0.499%")
#v(9pt)
#bar("Class E",270,"−0.792%")
#v(9pt)
#bar("七片",213,"−0.625%")
#v(24pt)
#text(size:12pt,weight:"bold")[复核路径]
#v(4pt)
#grid(columns:(65pt,1fr),gutter:10pt,
text(fill:teal)[第 1–2 节],[五位置联合量化的独立对照与结论边界。],
text(fill:teal)[第 3–5 节],[价差推导、实际编码规则、整数模型与权值量化证明。],
text(fill:teal)[第 6 节],[逐序列短窗成绩、原生一致性、代价与未验证项。])
#v(1fr)
#line(length:100%,stroke:0.6pt+light)
#text(size:9pt,fill:teal)[LB\_HIGH   /   QP 22、27、32、37   /   非正式全帧测试   /   H8 · D398]
]
'''
def convert(md):
    s=md.read_text()
    s=re.sub(r'\[([^\]]+)\]\((?!https://)[^)]+\)',r'\1',s)
    r=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=s,text=True,capture_output=True,check=True)
    if r.stderr:print(md.name);raise ValueError(r.stderr[:1100])
    return re.sub(r'^<[^<>]+>\n','',r.stdout,flags=re.M).replace('times.circle','⊗').replace('plus.circle','⊕')
files=sorted(doc.glob('[0-9]*.md'))
src=P('report.typ')
src.write_text(front+''.join('\n#pagebreak(weak:true)\n'+convert(q) for q in files))
try:typst.compile(str(src),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
except Exception as x:
    print(getattr(x,'diagnostic',str(x))[:1400]);raise
f=pdf.open(output)
print('documents',len(files),'pages',len(f),'bookmarks',len(f.get_toc()))
problems=[]
for j,page in enumerate(f):
    a=[t for t in page.get_text('blocks') if t[1]>40 and t[1]<796]
    over=[(round(t[2]),t[4][:30])for t in a if t[2]>555 or t[0]<38]
    if not a or over or '\ufffd'in page.get_text():problems.append([j+1,over])
    print(j+1,len(page.get_text()),a[0][4][:25] if a else '',round(max(t[3] for t in a)) if a else '')
    page.get_pixmap(matrix=pdf.Matrix(.84,.84)).save(f'page{j+1}.png')
print("check",problems)
