from common11 import *
tp=W.parents[1]/'atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'
if tp.exists():sys.path.insert(0,str(tp))
import typst,pymupdf as pdf,pypandoc
os.environ['RAYON_NUM_THREADS']='1'
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
tmp=R/'typeset';tmp.mkdir(exist_ok=True)
out=R/'delivery';out.mkdir(exist_ok=True)
front=r'''
#set document(title:"E11 · 条件概率与编码表示的协同选择", author:"E11 实验与数学研究")
#let navy=rgb("#102d48")
#let teal=rgb("#006659")
#let light=rgb("#c9d8dc")
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:10.3pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.65em,justify:true)
#set page(paper:"a4",margin:(left:19mm,right:19mm,top:21mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
视频熵编码    /    表示、量化和熵编码 #h(1fr) E11    ·    2026.12.18
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
重训练 Current   /   LB\_HIGH   /   研发短窗 #h(1fr) #counter(page).display("1")])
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
#show raw.where(block:true): set block(fill:rgb("#f1f6f9"),width:100%,inset:5pt,radius:2pt,breakable:false)
#page(header:none,footer:none)[
#v(4mm)
#text(size:10pt,weight:"bold",fill:teal)[E11　/　视频编码与信息表示　　　　2026.12.18]
#v(7mm)
#line(length:100%,stroke:1.7pt+teal)
#v(11mm)
#text(size:27pt,weight:"bold")[条件概率与编码表示的协同选择]
#v(4mm)
#text(size:13pt,fill:teal)[从系数产生、标签恢复到实际码流费用]
#v(10mm)
#grid(columns:(1fr,1fr,1fr),gutter:6pt,
..(("−1.7469%", "T1 对 Current"),("−0.5474%", "T1 对 W1"),("252.25%", "T1 解码时间")).map(it=>block(fill:rgb("#eaf4f4"),inset:11pt,width:100%)[#text(size:18pt,weight:"bold",fill:teal)[#it.at(0)] #linebreak() #text(size:9pt)[#it.at(1)]]))
#v(6mm)
#text(size:10.8pt)[完整条件树在七片短窗上超过压缩参考值，解码开销过高。按新增价值选型，从 K2 出发，V2 的耗时基本持平，B2 多省 0.1195% 码率。相对 W1 和 M4 暂无满足新增开销极限的升级。]
#v(6mm)
#text(size:12pt,weight:"bold")[固定存储下的两种表示]
#v(3mm)
@@chart@@
#text(size:9pt,fill:teal)[同一原始模型、相同判据与拓扑。柱长为相对 Current 的 6∶1∶1 降幅，单位为百分比。]
#v(7mm)
#block(fill:rgb("#f1f6f9"),inset:10pt)[
#text(weight:"bold")[证据范围] #linebreak()
原始重训练 Current ｜ LB\_HIGH ｜ Class C、E 七片等权 #linebreak()
每窗 32 帧 ｜ QP 22、27、32、37 ｜ 固定路径完整重放与原生解码 #linebreak()
改变决策另测三帧闭环，Class B 单列。未进行正式全帧测试。
]
]
#outline(title:[阅读索引],depth:2)
'''
def chart():
    def place(x,y,item):return f'#place(top+left,dx:{x}pt,dy:{y}pt,{item})\n'
    def caption(x,y,v,col='navy'):return place(x,y,'text(size:8.5pt,fill:'+col+')['+v+']')
    a=rows(M/'lab/means.csv')
    x='#block(height:161pt,width:100%)[\n'
    x+=caption(92,0,'逐树折叠 P','rgb("#467397")')+caption(225,0,'联合定价 J','teal')
    for i,k in enumerate([8,16,32,64,128]):
        y=19+i*28
        x+=caption(3,y+5,str(k)+' KiB')
        for j,(name,clr)in enumerate([('Front','rgb("#467397")'),('Joint','teal')]):
            z=-float(next(t for t in a if t['method']==name+'-p'+str(k) and t['scope']=='CE32' and t['category']=='CE')['bd_611_pct'])
            length=round(z*198,2)
            x+=place(62,y+10*j,'rect(height:7.2pt,width:'+str(length)+'pt,fill:'+clr+',stroke:none)')
            x+=caption(round(67+length,2),y+10*j-1,f'{z:.3f}',clr)
    return x+']\n'
front=front.replace('@@chart@@',chart())
def convert(md):
    s=re.sub(r'\\rm ([A-Za-z]+)',lambda t:r'\mathrm{'+t[1]+'}',md.read_text()).replace(r'\mathbf1',r'\mathbf{1}')
    s=re.sub(r'\[([^\]]+)\]\((?!https://)[^)]+\)',r'\1',s)
    s=re.sub(r'`([a-f0-9]{20})([a-f0-9]{20,44})`',r'`\1` `\2`',s)
    r=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=s,text=True,capture_output=True,check=True)
    if r.stderr:print(md.name);raise ValueError(r.stderr[:1100])
    v=re.sub(r'^<[^<>]+>\n','',r.stdout,flags=re.M)
    for mark in []:
        v=v.replace(mark, '#pagebreak(weak:true)\n'+mark)
    return v.replace(" sect "," ∩ ").replace(" #sym.sect "," ∩ ")
def render():
    files=sorted((D/'atg_e11').glob('[0-9]*.md'))
    src=tmp/'report.typ';output=(tmp/'proof.pdf' if len(sys.argv)>1 else out/'E11.pdf')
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







