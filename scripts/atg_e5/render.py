#!/usr/bin/env python3
"""Render all ATG5 volumes from Markdown with Pandoc, Typst, PyMuPDF."""
import sys, re, os, shutil, subprocess, math, json
from pathlib import Path
from importlib.util import find_spec
import typst
import pymupdf as pdf

base=Path(__file__).resolve().parents[2]
md=base/'docs/experiments/atg_e5'
out=Path(sys.argv[1] if len(sys.argv)>1 else base/'runs/atg_e5_20261215/PDF').resolve()
out.mkdir(exist_ok=True,parents=True)
temp = out.parent / 'typst'
temp.mkdir(exist_ok=True)
pandoc = None
if find_spec('pypandoc'):
    exe=Path(find_spec('pypandoc').origin).parent / 'files/pandoc'
    if exe.exists():
        pandoc=str(exe)
pandoc = os.environ.get('PANDOC',pandoc or shutil.which('pandoc'))
if not pandoc:
    raise SystemExit("Install pypandoc-binary or set PANDOC")
fontdir = os.environ.get('ATG_FONT_DIR',str(Path.home()/'.local/share/fonts'))
header=r'''
#set document(title:"可逐级遗忘的信息表示", author:"ATG · 第五阶段研究")
#let ink=rgb("#132d43")
#let accent=rgb("#006965")
#let ochre=rgb("#9b4d11")
#let faint=rgb("#ccdde3")
#set page(paper:"a4",margin:(x:20mm,top:21mm,bottom:20mm),
  header:context [#set text(fill:accent,size:8.6pt)
    分层信息表示与压缩极限 #h(1fr) ATG  /  05     ·     2026.12.15
    #v(-4pt)#line(length:100%,stroke:0.75pt+faint)],
  footer:context [#set text(size:8.5pt,fill:accent)
    基础数学研究  /  理论研究稿 #h(1fr) #counter(page).display("1")])
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:10.95pt,lang:"zh",region:"CN",fill:ink)
#set par(justify:true,leading:0.78em,spacing:1.02em)
#show heading: set block(sticky:true)
#show heading.where(level: 1): set text(fill:ink,size:18.3pt)
#show heading.where(level: 2): set text(fill:accent,size:13.7pt)
#show heading.where(level: 3): set text(fill:ink,size:11.6pt)
#show heading: set block(above:1em,below:0.56em)
#show strong: set text(fill:rgb("#064e52"))
#show link: set text(fill:rgb("#075b8e"))
#show math.equation.where(block:true): set text(size:11pt)
#show math.equation.where(block:true): set block(above:0.7em,below:0.7em)
#set table(stroke:0.45pt+faint,inset:4pt,fill:(_,y)=>if y==0 {rgb("#daeeee")} else if calc.rem(y,2)==0 {rgb("#f3f7fa")} else {white})
#show table: set text(size:8.6pt)
#show table: set par(justify:false,leading:0.53em)
#show raw: set text(font:("DejaVu Sans Mono","Noto Sans CJK SC"),size:7.8pt)
#show raw.where(block:true): set block(fill:rgb("#f1f6f9"),width:100%,inset:6pt,radius:3pt,breakable:true)
'''
cover=r'''
#page(header:none,footer:none)[
  #v(9mm)
  #text(fill:accent,weight:"bold",size:11pt)[第五阶段   /   信息表示与压缩的基础数学研究]
  #v(5mm)
  #line(length:100%,stroke:1.2pt+accent)
  #v(12mm)
  #text(size:28pt,weight:"bold")[可逐级遗忘的信息表示]
  #v(3mm)
  #text(size:15pt,fill:accent)[共享索引、算术近似与分层压缩的有限块极限]
  #v(13mm)
  #block(width:100%,height:59mm,fill:rgb("#eef6f5"),radius:4pt,inset:6mm)[
    #set text(size:8.7pt)
    #for (x, label) in ((11,"输入行"),(67,"精细表示"),(129,"粗略表示")) {
      place(top+left,dx:x*1mm,dy:0pt,text(fill:accent,weight:"bold",label))
    }
    #let a=(0,0,1,2,2,3,4,4,4)
    #let b=(0,0,1,1,1)
    #let x1=16mm
    #let x2=75mm
    #let x3=136mm
    #let y1(i)=(8.5+i*4.35)*1mm
    #let y2(i)=(10+i*7.8)*1mm
    #let y3(i)=(14+i*18)*1mm
    #for (i,j) in a.enumerate() {
      place(top+left,line(start:(x1,y1(i)),end:(x2,y2(j)),stroke:0.7pt+rgb("#749da4")))
      place(top+left,dx:x1 - 1mm,dy:y1(i) - 1mm,circle(radius:1mm,fill:ink))
    }
    #for (i,j) in b.enumerate() {
      place(top+left,line(start:(x2,y2(i)),end:(x3,y3(j)),stroke:1.1pt+accent))
      place(top+left,dx:x2 - 1.4mm,dy:y2(i) - 1.4mm,circle(radius:1.4mm,fill:accent))
    }
    #for i in range(2) {place(top+left,dx:x3 - 1.9mm,dy:y3(i) - 1.9mm,circle(radius:1.9mm,fill:ochre))}
  ]
  #v(8mm)
  #set text(size:11pt)
  精细记录一旦删减，后续任务只能依赖留下来的状态。本文研究这种限制如何决定最小码长、有限块偏差和独立任务联合表示的代价。
  #v(1fr)
  #line(length:100%,stroke:0.6pt+faint)
  #v(2mm)
  #text(size:9pt,fill:accent)[数学研究稿     ·     2026 年 12 月 15 日 #h(1fr) ATG   /   05]
]
#outline(title:[分卷目录],depth:1,indent:auto)
#v(8mm)
#text(fill:accent,weight:"bold")[阅读提示]
#v(1mm)
总报告给出对象、结论和例子。证明卷以 A 至 J 编号，可按定理号查阅。文献卷与边界卷分别列出已知结果和失效情形。应用卷只讨论可计算的数学问题。复核卷说明哪些环节已经机器验证。
#v(5mm)
#text(size:9.6pt,fill:ink)[全部对数默认以 2 为底。文中的位数是明确定义的表示成本，不包含视频编解码试验数据。]
#pagebreak()
'''
data = json.loads((md/'reference.json').read_text(encoding='utf-8'))['third']['finite']
coords = str(tuple((int(math.log2(row[0])),row[3]) for row in data))
figures = Path(__file__).with_name("figures.typ").read_text(encoding='utf-8').replace('__DATA__',coords)
cover = cover.replace('#pagebreak()',figures+'\n#pagebreak()')

def to_typst(f):
    s=f.read_text(encoding="utf-8")
    s=re.sub(r'\[([^\]]+)\]\((?!https:)([^)]+)\)',r'\1',s)
    s=re.sub(r'\{\\rm (\w+)\}',r'{\\mathrm{\1}}',s)
    s=re.sub(r'\^\{([甲乙])\}',r'^{\\text{\1}}',s)
    s=re.sub(r'`([0-9a-f]{32})([0-9a-f]{32})`',r'`\1` `\2`',s)
    a=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],
        input=s,text=True,capture_output=True,check=True)
    if a.stderr:
        print(f.name,a.stderr[:1800])
    v=a.stdout.replace("sect.big","⋂").replace(" sect "," ∩ ").replace("times.circle.big","⊗").replace("plus.circle","⊕").replace("times.circle","⊗")
    v=re.sub(r'^<[^<>]+>\n','',v,flags=re.M)
    return v

def compile_file(name,content):
    typ=temp/(name+'.typ')
    typ.write_text(header+content,encoding='utf-8')
    target=out/(name+'.pdf')
    try:
        typst.compile(str(typ),output=str(target),font_paths=[fontdir])
    except Exception as e:
        print(getattr(e,'diagnostic',str(e))[:3000])
        raise
    doc=pdf.open(target)
    bad=[]
    print(name,len(doc),'pages',len(doc.get_toc()),'outline entries')
    for i,p in enumerate(doc):
        blocks=[r for r in p.get_text('blocks') if r[1]>45 and r[1]<785]
        overflow=[(round(x[2]),x[4][:28]) for x in blocks if x[2]>550 or x[0]<44]
        if overflow or '\ufffd' in p.get_text():
            bad.append((i+1,overflow[:4]))
        if name=="ATG5" and '--preview' in sys.argv:
            p.get_pixmap(matrix=pdf.Matrix(1.22,1.22)).save(str(temp/f'p{i+1}.png'))
    if bad:
        print(name,'layout to inspect',bad[:20])
    doc.close()
files=sorted(md.glob('[0-9][0-9]_*.md'))
parts=[to_typst(f) for f in files]
compile_file('ATG5',cover+'\n#pagebreak()\n'.join(parts))
for f,part in zip(files,parts):
    compile_file(f.stem,part)
