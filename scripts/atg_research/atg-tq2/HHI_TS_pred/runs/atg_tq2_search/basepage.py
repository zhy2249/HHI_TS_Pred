from pathlib import Path as P
import typst, pymupdf as pdf,pypandoc
import re,sys,os,subprocess
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=P(sys.argv[1])
output=P(sys.argv[2])
front=r'''
#set document(title:"TQ2 · 依赖量化中的可恢复选择", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:11pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.65em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    依赖量化中的可恢复选择 #h(1fr) TQ2    ·    2026.12.19
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    相位约束下的联合反量化    /    历史轨迹复核 #h(1fr) #counter(page).display("1")])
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
#text(fill:teal,size:11pt,weight:"bold")[TQ2    /    变换系数表示与量化] #h(1fr) #text(size:9pt)[2026.12.19]
#v(5pt)#line(length:100%,stroke:1.1pt+teal)
#v(20pt)
#text(size:25pt,weight:"bold")[依赖量化中的可恢复选择]
#v(7pt)
#text(size:13.4pt,fill:teal)[两位校验的几何极限与相位约束下的联合反量化]
#v(24pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:12pt,weight:"bold")[一个可以验证的问题] \
如果不另外传输量化器初态，解码器仅从幅值奇偶可以恢复哪些重建选择？若整条路径不适合切换，能否只在同一块内部重新分配部分重建量？
]
#v(16pt)
#text(size:12pt,weight:"bold")[固定非零支撑上，最优最小平方距离随支撑大小的变化]
#v(7pt)
#let band(name,v)=grid(columns:(78pt,1fr),gutter:5pt,align:(left+horizon),text(size:9.8pt)[#name],stack(dir:ltr,spacing:6pt,rect(height:11pt,width:v*28pt,fill:if v==4 {blue}else{teal},stroke:none),text(size:10pt,weight:"bold")[#v]))
#band("1–7 个",4)
#v(5pt)
#band("8–10 个",5)
#v(5pt)
#band("11–12 个",6)
#v(5pt)
#band("13–14 个",7)
#v(5pt)
#band("15–16 个",8)
#v(5pt)
#band("17 个起",9)
#v(4pt)
#text(fill:blue,size:9pt)[四状态、活动时钟和未缩放索引。零初态基准恒为 4。距离改善不直接对应节码量。]
#v(16pt)
#grid(columns:(67pt,1fr),gutter:9pt,
text(fill:teal)[第 1–4 节],[校验、扭转边界、三角归约、距离上限及等号构造。],
text(fill:teal)[第 5–8 节],[真实代价反例、幅值分配、整数实现与前缀选择。],
text(fill:teal)[第 9–10 节],[局部失真、两个原生短窗、适用边界与工程复现。])
#v(1fr)
#line(length:100%,stroke:0.6pt+light)
#text(size:9pt,fill:teal)[规范性研究原型 D1   /   独立的量化与重建规则   /   未做全帧测试]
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
