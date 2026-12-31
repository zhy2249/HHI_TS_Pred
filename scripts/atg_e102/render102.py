from common102 import *
tp=W.parents[1]/'atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'
if tp.exists():sys.path.insert(0,str(tp))
import typst,pymupdf as pdf,pypandoc
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
tmp=R/'typeset';tmp.mkdir(exist_ok=True)
out=R/'delivery';out.mkdir(exist_ok=True)
front=r'''
#set document(title:"E10.2 · 有限资源下的统一概率引擎", author:"E10.2 实验与数学研究")
#let navy=rgb("#102d48")
#let teal=rgb("#006659")
#let light=rgb("#c9d8dc")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:10.3pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.65em,justify:true)
#set page(paper:"a4",margin:(left:19mm,right:19mm,top:21mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
视频熵编码    /    整数概率与熵编码 #h(1fr) E10.2    ·    2026.12.18
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
重训练 Current   /   LB#h(1pt)HIGH   /   研发短窗 #h(1fr) #counter(page).display("1")])
#show heading: set text(fill:teal)
#show heading.where(level:1): set text(size:17pt,fill:navy)
#show heading.where(level:2): set text(size:13pt)
#show heading.where(level:3): set text(size:11pt)
#show link: set text(fill:rgb("#145898"))
#show math.equation.where(block:true): set text(size:10.2pt)
#show math.equation.where(block:true): set block(above:0.65em,below:0.65em)
#set table(stroke:0.45pt+light,inset:4pt,fill:(_,j)=>if j==0 {rgb("#d5eeeb")} else if calc.rem(j,2)==0 {rgb("#f3f7fa")} else {white})
#show table: set text(size:7.7pt)
#show table: set par(justify:false,leading:0.52em)
#show raw: set text(font:("DejaVu Sans Mono","Noto Sans CJK SC"),size:7.8pt)
#show raw.where(block:true): set block(fill:rgb("#f1f6f9"),width:100%,inset:5pt,radius:2pt,breakable:true)
#page(header:none,footer:none)[
#v(8mm)
#text(size:11pt,fill:teal,weight:"bold")[E10.2   /   视频熵编码研究   /   2026 年 12 月 18 日]
#v(5mm)
#line(length:100%,stroke:1.4pt+teal)
#v(8mm)
#text(size:27pt,weight:"bold")[有限资源下的统一概率引擎]
#v(3mm)
#text(size:13pt,fill:teal)[CABAC 的有序整数映射、历史压缩与可变计算预算]
#v(14mm)
#grid(columns:(1fr,1fr,1fr,1fr),gutter:6pt,
..(("−1.207%", "C/E 七片等权"), ("102.87%", "相对解码时间"), ("16,380 B", "定长逻辑模型"), ("432 B", "每子流额外状态")).map(it=>block(fill:rgb("#eaf4f4"),width:100%,inset:12pt)[
#text(size:15pt,weight:"bold")[#it.at(0)]
#linebreak()
#text(size:8.5pt)[#it.at(1)]
]))
#v(7mm)
#text(size:10.6pt)[W1 对照重训练 Current。32 帧四点固定路径重放，逐点原生解码核对。新时间位置的两片三帧原生编码为 −0.903%。不同窗口单列。]
#v(9mm)
#block(inset:(left:11pt,right:7pt,top:6pt,bottom:6pt),stroke:(left:2pt+teal))[
在不新增参考帧访问的条件下，估计器如何选择值得保留的历史？哪些地址与参数可以共用？当缩短预测路径时，哪些收益可以保留，哪些依赖仍会限制硬件吞吐？
]
#v(6mm)
#text(fill:teal,size:9pt,weight:"bold")[相对 Current 的解码 CPU 时间（越低越好）]
@@plot@@
#text(size:8pt)[同窗正反序计时。橙色点的定长模型超过 16 KiB。]
#v(1fr)
#text(fill:teal,weight:"bold")[实验边界]
#v(2mm)
LB_HIGH　/　固定决策　/　QP 22、27、32、37。未开展正式全帧测试。软件 CPU 时间、模型数据布局与硬件实现风险分别讨论。
]
#outline(title:[阅读索引],depth:2)
'''
def plot():
    ratios={x['tag']:float(x['rel'])for x in rows(R/'timing/matched/totals.csv')}
    gain={x['method']:-float(x['bd_611_pct'])for x in rows(M/'Core/compare_means.csv') if x['reference']=='Current'and x['category']=='CE'}
    ratio=lambda v:ratios['E101'if v=='E2'else v]
    x=lambda d:35+(d-1)*800
    y=lambda t:148-(t-100)*15
    def at(a,b,z):return '#place(top+left,dx:%.2fpt,dy:%.2fpt,%s)\n'%(a,b,z)
    def label(a,b,z,col='navy'):return at(a,b,'text(size:8.2pt,fill:'+col+')['+z+']')
    tex='#block(height:188pt,width:100%)[\n'
    tex+=at(x(1.2),y(103),'rect(width:240pt,height:45pt,fill:rgb("#eaf5f1"),stroke:none)')
    for t in [100,102,103,105,107,109]:
        tex+=at(x(1),y(t),'line(length:400pt,stroke:0.42pt+'+('teal' if t==103 else 'light')+')')
        tex+=label(4,y(t)-3,f'{t}%', 'teal'if t==103 else 'navy')
    for h in range(6):
        n=1+h/10
        if h==2:tex+=at(x(n),y(109),'line(end:(0pt,135pt),stroke:0.5pt+teal)')
        tex+=label(x(n)-7,155,f'{n:.1f}', 'teal'if h==2 else 'navy')
    for n,dx,dy in [('W1',9,4),('U1',7,-8),('U2',7,-7),('V3',-20,-8),('E2',7,-4),('V2',7,-7)]:
        i,j=x(gain[n]),y(ratio(n))
        color='teal' if n=='W1'else 'rgb("#ad5715")'if n in ('V2','E2')else 'navy'
        tex+=at(i-3.6,j-3.6,'circle(radius:3.6pt,fill:'+color+',stroke:0.5pt+white)')
        tex+=label(i+dx,j+dy,('E10.1 E2'if n=='E2'else n),color)
    tex+=label(277,134,'同版压缩与时间目标区','teal')
    tex+=label(135,175,'C/E 七片加权 BD-rate 降幅（%） →')
    return tex+']\n'
front=front.replace('@@plot@@',plot())
def convert(md):
    s=md.read_text()
    s=re.sub(r'\[([^\]]+)\]\((?!https://)[^)]+\)',r'\1',s)
    s=re.sub(r'`([a-f0-9]{20})([a-f0-9]{20,44})`',r'`\1` `\2`',s)
    r=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=s,text=True,capture_output=True,check=True)
    if r.stderr:print(r.stderr[:490])
    v=re.sub(r'^<[^<>]+>\n','',r.stdout,flags=re.M)
    for mark in []:
        v=v.replace(mark, '#pagebreak(weak:true)\n'+mark)
    return v.replace(" sect "," ∩ ")
def render():
    files=sorted((D/'atg_e102').glob('[0-9]*.md'))
    src=tmp/'report.typ';output=out/'E102.pdf'
    write(src,front+''.join('\n#pagebreak(weak:true)\n'+convert(q) for q in files))
    try:typst.compile(str(src),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
    except Exception as x:
        print(getattr(x,'diagnostic',str(x))[:850]);raise
    f=pdf.open(output)
    print('documents',len(files),'pages',len(f),'bookmarks',len(f.get_toc()))
    problems=[]
    for j,page in enumerate(f):
        a=[t for t in page.get_text('blocks') if t[1]>42 and t[1]<792]
        over=[(round(t[2]),t[4][:30])for t in a if t[2]>558 or t[0]<39]
        if not a or over or '\ufffd'in page.get_text():problems.append([j+1,over])
        if j in [0,1,2,5,13,len(f)-1]:page.get_pixmap(matrix=pdf.Matrix(.81,.81)).save(str(tmp/f'{j+1}.png'))
    print("check",problems[:18]);write(tmp/"layout.json",json.dumps(problems,ensure_ascii=False))
    print('page density',[(j+1,len(p.get_text()))for j,p in enumerate(f)if len(p.get_text())<142])
    f.close();sync()
if __name__=='__main__':render()

