from pathlib import Path as P
import typst, pymupdf as pdf,pypandoc
import re,sys,os,subprocess
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=P(sys.argv[1])
output=P(sys.argv[2])
front=r'''
#set document(title:"TQ4 · 变换量化结构与率失真优化", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:12.55pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.83em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    变换量化结构与率失真优化 #h(1fr) TQ4    ·    2026.12.20
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    重建集合和编码选择    /    历史轨迹复核 #h(1fr) #counter(page).display("1")])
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
#text(size:11.5pt,fill:teal,weight:"bold")[TQ4   /   变换与量化]#h(1fr)#text(size:9pt)[2026.12.20]
#v(6pt)#line(length:100%,stroke:0.8pt+teal)
#v(30pt)
#text(size:24pt,weight:"bold")[变换量化结构与率失真优化]
#v(8pt)
#text(size:13pt,fill:teal)[从首个非零级的暴露条件到可传输的重建规则]
#v(22pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11pt,weight:"bold")[阶段结论] \
在四段开发窗口中，对原格点重新选字可获得约 0.128% 的局部等效节省。联合设计的 U1 另有约 0.049%。新格点本身有负点，尚无证据表明能稳定降低等质量码率。
]
#v(18pt)
#text(size:11.4pt,weight:"bold")[同一入口下，格点本身贡献多少]
#v(10pt)
#let graph(n,b,d) = grid(columns:(63pt,245pt,1fr),align:left+horizon,gutter:6pt,text(size:10pt)[#n],stack(dir:ttb,spacing:4pt,
 grid(columns:(42pt,1fr),gutter:1pt,align:left+horizon,align(right,[]),rect(width:(b*1000pt),height:8pt,fill:blue,stroke:none)),
 grid(columns:(42pt,1fr),gutter:1pt,align:left+horizon,align(right,if d < 0 {rect(width:(-d*1000pt),height:8pt,fill:rgb("#b35439"),stroke:none)} else {[]}),if d > 0{rect(width:(d*1000pt),height:8pt,fill:teal,stroke:none)} else {[]})
),stack(dir:ttb,spacing:2pt,text(size:9pt,fill:blue)[#b%],text(size:9pt,fill:if d < 0 {rgb("#b35439")} else {teal})[#d%]))
#grid(columns:1,gutter:11pt,graph("Race · 27",0.0935,0.0150),graph("Race · 37",0.1061,-0.0305),graph("Four · 27",0.1657,0.0835),graph("Four · 37",0.1468,0.1273))
#v(11pt)
#text(size:9pt,fill:blue)[蓝色为原格点重选] #h(12pt)#text(size:9pt,fill:teal)[绿色为新格点净改善] #h(12pt)#text(size:9pt,fill:rgb("#b35439"))[棕色为回退]
#v(8pt)
#text(size:9pt)[各点以三帧总 bit 为分母。新格点列已计规则及标识，正值为节省。]
#v(18pt)
#grid(columns:(74pt,1fr),gutter:9pt,
text(fill:teal)[第 1–4 节],[样本覆盖、格点曝光、P1 与真实价格],
text(fill:teal)[第 5–9 节],[稳健投影、U1、可解码规则和最优选择],
text(fill:teal)[第 10–12 节],[受控消融与真实闭环],
text(fill:teal)[第 13–14 节],[实现成本、结论与建议])
#v(1fr)
#text(size:9pt,fill:teal)[只报告已验证范围   /   真实单点不等同于等质量 BD-rate]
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
