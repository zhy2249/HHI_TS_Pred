from pathlib import Path as P
import typst, pymupdf as pdf,pypandoc
import re,sys,os,subprocess
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=P(sys.argv[1])
output=P(sys.argv[2])
front=r'''
#set document(title:"TQ3 · 率失真几何与可恢复的量化表示", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:12.55pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.83em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    率失真几何与可恢复的量化表示 #h(1fr) TQ3    ·    2026.12.19
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    R2 重建与实际代价    /    历史轨迹复核 #h(1fr) #counter(page).display("1")])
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
#text(size:11.5pt,fill:teal,weight:"bold")[TQ3   /   变换与量化]#h(1fr)#text(size:9pt)[2026.12.19]
#v(6pt)#line(length:100%,stroke:0.8pt+teal)
#v(30pt)
#text(size:24pt,weight:"bold")[率失真几何与可恢复的量化表示]
#v(8pt)
#text(size:13pt,fill:teal)[解码器能恢复什么，编码器又应为此付出多少代价]
#v(22pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11pt,weight:"bold")[阶段结论] \
同一量化字可以恢复额外的交流结构。把这种修正放回编码器实际失真评价后，局部改善明显缩小。四个三帧窗口全部通过重建核验，整体压缩价值仍待验证。
]
#v(18pt)
#text(size:11.3pt,weight:"bold")[R2 局部节省如何随评价方式变化]
#v(7pt)
#let bar(x,c) = rect(width:(x*220pt/215),height:7pt,fill:c,stroke:none,radius:1pt)
#let row(name,x,y)=grid(columns:(65pt,230pt,1fr),gutter:5pt,align:left+horizon,
text(size:9pt)[#name],stack(dir:ttb,spacing:3pt,bar(x,blue),bar(y,teal)),stack(dir:ttb,spacing:3.5pt,text(size:8.3pt,fill:blue)[#x bit],text(size:8.3pt,fill:teal)[#y bit]))
#grid(columns:1,gutter:8pt,row("Race · 27",213.84,27.79),row("Race · 37",43.69,27.85),row("Four · 27",176.30,57.34),row("Four · 37",132.49,33.37))
#v(7pt)
#text(size:9pt,fill:blue)[蓝色取滤波前亮度误差] #h(13pt) #text(size:9pt,fill:teal)[绿色取实际搜索失真]
#v(6pt)
#text(size:9pt)[按区域实际乘子换算，未计序列标识。两者均为固定入口下的等效量。]
#v(17pt)
#grid(columns:(74pt,1fr),gutter:9pt,
text(fill:teal)[第 1–3 节],[共同答案、方向价格与 DQ 终态的限制],
text(fill:teal)[第 4–6 节],[曲率上界、重建集合与双端整数执行],
text(fill:teal)[第 7–9 节],[真实局部代价、规则选择与改选阈值],
text(fill:teal)[第 10–13 节],[原生闭环、失败样例、工程成本与后续判断])
#v(1fr)
#text(size:9pt,fill:teal)[只报告已验证范围   /   真实单点不等同于等质量 BD-rate]
]
'''
def convert(md):
    s=md.read_text().replace(r'\mathbf1',r'\mathbf{1}')
    s=re.sub(r'\[([^\]]+)\]\((?!https://)[^)]+\)',r'\1',s)
    r=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=s,text=True,capture_output=True,check=True)
    if r.stderr:print(md.name);raise ValueError(r.stderr[:1100])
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
