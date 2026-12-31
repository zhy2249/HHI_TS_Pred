from pathlib import Path as P
import typst, pymupdf as pdf,pypandoc
import re,sys,os,subprocess
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=P(sys.argv[1])
output=P(sys.argv[2])
front=r'''
#set document(title:"TQ1 · 量化路径的等价、保留与选择", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:11.15pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.65em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    量化路径的等价、保留与选择 #h(1fr) TQ1    ·    2026.12.19
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    四状态依赖量化    /    历史轨迹复核 #h(1fr) #counter(page).display("1")])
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
#v(8mm)
#text(fill:teal,size:11pt,weight:"bold")[TQ1  /  变换、量化与系数表示                               ] #h(1fr) #text(fill:blue,size:9pt)[分析稿   ·   2026 年 12 月 19 日]
#v(6pt)#line(length:100%,stroke:1.1pt+teal)
#v(24pt)
#text(size:25pt,weight:"bold")[量化路径的等价、保留与选择]
#v(5pt)
#text(size:13.5pt,fill:teal)[从可逐级遗忘的信息表示到五个低频系数的联合选择]
#v(24pt)
#block(width:100%,inset:14pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11.6pt,weight:"bold")[核心问题]\
编码器保留一个系数候选，需要为它保存哪些区别？如果两种表示能让后续语法看到相同的状态，哪些概率规律还能改变最优选择？
]
#v(18pt)
#text(size:12pt,weight:"bold")[两种表示如何在 DC 前汇合]
#v(5pt)
#let cell(a,col)=box(width:32pt,height:28pt,radius:3pt,fill:if a==1 {col} else {rgb("#e6eef1")})[#align(center+horizon)[#text(size:12pt,weight:"bold",fill:if a==1 {white} else {navy})[#a]]]
#grid(columns:(52pt,1fr,34pt,1fr),rows:(auto,auto,auto),gutter:6pt,align:(left+horizon),
[扫描位],grid(columns:5*(32pt,),gutter:3pt,..(5,4,3,2,1).map(a=>align(center)[#text(size:9pt)[#a]])),[],[相同的后续接口],
[表示 A],grid(columns:5*(32pt,),gutter:3pt,..(0,1,0,1,0).map(a=>cell(a,blue))),[→],[总幅值 2，非零数 2，偶位校验 0],
[表示 B],grid(columns:5*(32pt,),gutter:3pt,..(1,0,1,0,0).map(a=>cell(a,teal))),[→],[同一预算、DQ 出口和 DC 基础偏移])
#v(6pt)
#text(size:9pt,fill:blue)[两种表示之间至少需要一步同时改变四处。是否值得改变，还取决于真实像素失真和价格差。]
#v(18pt)
#text(size:12pt,weight:"bold")[阅读要点]
#v(5pt)
#grid(columns:(52pt,1fr),gutter:9pt,
text(fill:teal,weight:"bold")[第 1–3 节],[从已有理论回到实际扫描和预算，明确能够精确回答的查询。],
text(fill:teal,weight:"bold")[第 4–6 节],[证明四点连通界、共同价格抵消条件以及双参数模型的候选上限。],
text(fill:teal,weight:"bold")[第 7–9 节],[用 24 帧历史记录检验机制，给出可实现的编码器选择规则和验收边界。])
#v(1fr)
#line(length:100%,stroke:0.6pt+light)
#text(fill:teal,size:9.1pt)[本轮没有新增编码实验。条件对数费用、索引距离和保留数量均不能替代实际 BD-rate。]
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
