from pathlib import Path as P
import typst, pymupdf as pdf,pypandoc
import re,sys,os,subprocess
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=P(sys.argv[1])
output=P(sys.argv[2])
front=r'''
#set document(title:"DQ · 依赖量化的路径保留与真实代价", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:12.55pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.83em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    依赖量化的路径保留与真实代价 #h(1fr) DQ    ·    2026.12.20
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    同状态合并与重新计价    /    历史轨迹复核 #h(1fr) #counter(page).display("1")])
#show heading: set text(fill:teal)
#show heading.where(level:1): set text(size:17pt,fill:navy)
#show heading.where(level:2): set text(size:13.6pt)
#show link: set text(fill:rgb("#155581"))
#show math.equation.where(block:true): set text(size:12pt)
#show math.equation.where(block:true): set block(above:0.62em,below:0.62em)
#set table(stroke:0.36pt+light,inset:5pt,fill:(_,j)=>if j==0 {rgb("#d5eeeb")} else if calc.rem(j,2)==0 {rgb("#f3f7fa")} else {white})
#show table: set text(size:10pt)
#show table: set par(justify:false,leading:0.5em)
#show raw: set text(font:("DejaVu Sans Mono","Noto Sans CJK SC"),size:8.35pt)
#page(header:none,footer:none)[
#v(12pt)
#text(size:11.5pt,fill:teal,weight:"bold")[DQ   /   变换与量化]#h(1fr)#text(size:9pt)[2026.12.20]
#v(6pt)#line(length:100%,stroke:0.8pt+teal)
#v(30pt)
#text(size:24pt,weight:"bold")[依赖量化的路径保留与真实代价]
#v(8pt)
#text(size:13pt,fill:teal)[从一次被丢弃的转移，判断可回收空间与解码端边界]
#v(22pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11pt,weight:"bold")[阶段结论] \
当前 DQ 的中途合并确实会淘汰更好的表示。四段主样本中，单次中途替换的增量约 0.111%，与终态重排的约 0.108% 相近。这个机会可以先在编码器内验证。
]
#v(15pt)
#text(size:11.8pt,weight:"bold")[每个块多复查几条才值得]
#v(9pt)
#let pair(n,b,d) = grid(columns:(60pt,255pt,1fr),align:left+horizon,gutter:8pt,
  text(size:10pt)[#n 条],
  stack(dir:ttb,spacing:4pt,rect(width:(b*2.50pt),height:7pt,fill:blue,stroke:none),rect(width:(d*2.50pt),height:7pt,fill:teal,stroke:none)),
  stack(dir:ttb,spacing:3pt,text(size:9pt,fill:blue)[#b%],text(size:9pt,fill:teal)[#d%]))
#grid(columns:1,gutter:10pt,pair(1,46.8,57.2),pair(2,66.8,68.1),pair(4,82.6,75.1),pair(8,92.1,88.3),pair(16,95.6,96.0))
#v(9pt)
#text(fill:blue,size:9pt)[蓝色　主分析四点] #h(22pt)#text(fill:teal,size:9pt)[绿色　追加验证两点]
#v(6pt)
#text(size:9pt)[显示单次中途替换节省的回收比例，已先重排终态和最后一列。]
#v(18pt)
#grid(columns:(75pt,1fr),gutter:10pt,
text(fill:teal)[第 1–3 节],[真实入口、被丢弃的边与安全合并条件],
text(fill:teal)[第 4–6 节],[收益拆分、复查预算、翻盘的实际原因],
text(fill:teal)[第 7–9 节],[共同出口构造、隐藏符号的费用和后续方向])
#v(1fr)
#text(size:9pt,fill:teal)[三帧诊断    /    仅作局部等效码量分析，未测 BD-rate]
]
'''
def convert(md):
    s=md.read_text().replace(r'\mathbf1',r'\mathbf{1}')
    s=re.sub(r'\[([^\]]+)\]\((?!https://)[^)]+\)',r'\1',s)
    r=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=s,text=True,capture_output=True,check=True)
    if r.stderr:print(md.name);raise ValueError(r.stderr[:1100])
    r.stdout=re.sub(r'parallel ([^$]*?) parallel',lambda m:"norm("+m[1]+")",r.stdout)
    r.stdout=r.stdout.replace("parallel z parallel","norm(z)").replace("parallel v parallel","norm(v)").replace("parallel epsilon.alt parallel","norm(epsilon.alt)").replace("parallel Pi_U e parallel","norm(Pi_U e)")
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
