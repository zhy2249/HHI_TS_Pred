from pathlib import Path as P
import typst, pymupdf as pdf,pypandoc
import re,sys,os,subprocess
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=P(sys.argv[1])
output=P(sys.argv[2])
front=r'''
#set document(title:"TQ2 · 量化搜索与可恢复的变换方向", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:10.65pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.65em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    量化搜索与可恢复的变换方向 #h(1fr) TQ2    ·    2026.12.19
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    D1 搜索与 Z1 变换重建    /    历史轨迹复核 #h(1fr) #counter(page).display("1")])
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
#v(12pt)
#text(size:11.5pt,fill:teal,weight:"bold")[TQ2   /   变换与量化]#h(1fr)#text(size:9pt)[2026.12.19]
#v(6pt)#line(length:100%,stroke:0.8pt+teal)
#v(30pt)
#text(size:24pt,weight:"bold")[量化搜索与可恢复的变换方向]
#v(8pt)
#text(size:13pt,fill:teal)[D1 的整数最优性判据与 Z1 的支撑补全实验]
#v(22pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11pt,weight:"bold")[两项独立判断] \
已知重建规则时，量化器要保留哪些候选？只知道部分系数时，解码器能恢复哪些重建方向？前者用代价证明筛选路径，后者用反射对称性排除无法确定的分量。
]
#v(20pt)
#text(size:12pt,weight:"bold")[四种频率奇偶标签中，哪些可以出现非零补充值]
#v(9pt)
#let squares(a,b)=grid(columns:(20pt,20pt),gutter:3pt,..range(4).map(i=>rect(width:20pt,height:20pt,radius:1pt,stroke:none,fill:if a.contains(i){blue}else if b.contains(i){teal}else{light})))
#grid(columns:3,gutter:16pt,align:center,
stack(dir:ttb,spacing:6pt,squares((0,),()),text(size:9pt)[只观察一种]),
stack(dir:ttb,spacing:6pt,squares((1,2),()),text(size:9pt)[只观察两种]),
stack(dir:ttb,spacing:6pt,squares((0,1,2),(3,)),text(size:9pt)[三种可以产生第四种]))
#v(10pt)
#text(size:9pt,fill:navy)[蓝色为已观察标签，灰色为强制零，绿色仅表示对称性允许。每格代表一种频率奇偶组合，不是单个系数。]
#v(19pt)
#grid(columns:(72pt,1fr),gutter:10pt,
text(fill:teal)[第 1–3 节],[整数阈值、三种顺序状态、精确求解和 HHI 候选复核。],
text(fill:teal)[第 4–6 节],[可恢复性、逐级投影、零量化区域与 Z1 整数算法。],
text(fill:teal)[第 7–8 节],[局部误差、原生编解码、限制及工程成本。])
#v(1fr)
#line(length:100%,stroke:0.6pt+light)
#text(size:9pt,fill:teal)[只报告已验证范围   /   真实单点不等同于等质量 BD-rate]
]
'''
def convert(md):
    s=md.read_text().replace(r'\mathbf1',r'\mathbf{1}')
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
