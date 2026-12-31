from cohort import *
tp=W.parents[1]/'atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'
if tp.exists():sys.path.insert(0,str(tp))
import typst,pymupdf as pdf,pypandoc
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
tmp=R/'typeset';tmp.mkdir(exist_ok=True)
out=R/'delivery';out.mkdir(exist_ok=True)
front=r'''
#set document(title:"E10.1 · 非时域统一熵编码", author:"E10.1 实验与数学研究")
#let navy=rgb("#102d48")
#let teal=rgb("#006659")
#let light=rgb("#c9d8dc")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:10.3pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.65em,justify:true)
#set page(paper:"a4",margin:(left:19mm,right:19mm,top:21mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
视频熵编码    /    非时域预测 #h(1fr) E10.1    ·    2026.12.18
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
#v(11mm)
#text(size:14pt,fill:teal)[E10.1     /     视频熵编码研究]
#v(6mm)
#text(size:27pt,weight:"bold")[非时域统一熵编码]
#v(3mm)
#text(size:14pt)[无表概率迁移、同族历史与有限访问预算]
#v(12mm)
#line(length:100%,stroke:1pt+teal)
#v(4mm)
#text(size:11pt,fill:teal)[E2　相对原始重训练 Current]
#v(2mm)
#text(size:36pt,fill:navy)[−1.342%]
#v(1mm)
#text(size:11pt)[C/E 七片等权 6∶1∶1 BD-rate  ·  四点  ·  每点 32 帧]
#v(5mm)
#text(size:10pt)[固定决策重放与原生解码核验。新位置三帧原生两片均值为 −1.115%。]
#v(11mm)
#block(width:100%,inset:12pt,fill:rgb("#eaf4f4"))[
通过联合条件产生一个有符号分数，以整数运算更新概率行。无需新增参考图像素、运动场、划分或残差标签访问。E2 模型常规逻辑布局 32,212 字节，每个子流额外预测状态 968 字节。
]
#v(1fr)
#text(size:10pt,fill:teal)[2026 年 12 月 18 日   ·   研究与复核版]
#v(2mm)
正式全帧测试尚未启动。原生短窗与重放、整机时间和硬件资源分列。
]
#outline(title:[目录],depth:2,indent:1em)
'''
def convert(md):
    s=md.read_text()
    s=re.sub(r'\[([^\]]+)\]\((?!https://)[^)]+\)',r'\1',s)
    s=re.sub(r'`([a-f0-9]{20})([a-f0-9]{20,44})`',r'`\1` `\2`',s)
    r=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=s,text=True,capture_output=True,check=True)
    if r.stderr:print(r.stderr[:490])
    v=re.sub(r'^<[^<>]+>\n','',r.stdout,flags=re.M)
    for mark in ['== 三　构建和独立复核','== 四　阶段结论与建议']:
        v=v.replace(mark, '#pagebreak(weak:true)\n'+mark)
    return v
def render():
    files=sorted((D/'atg_e101').glob('[0-9]*.md'))
    src=tmp/'report.typ';output=out/'E101.pdf'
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
    print('check',problems[:18])
    print('page density',[(j+1,len(p.get_text()))for j,p in enumerate(f)if len(p.get_text())<142])
    f.close();sync()
if __name__=='__main__':render()

