#!/usr/bin/env python3
"""Render E8.4 volumes from Markdown with Pandoc, Typst, PyMuPDF."""
import sys, re, os, shutil, subprocess, math, json
from pathlib import Path
from importlib.util import find_spec
import typst
import pymupdf as pdf

base=Path(__file__).resolve().parents[2]
md=base/'docs/experiments/atg_e84'
out=Path(sys.argv[1] if len(sys.argv)>1 else base/'runs/atg_e84_20261216/PDF').resolve()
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
#set document(title:"E8.4 F2 等价解码加速", author:"ATG · E8.4")
#let ink=rgb("#132d43")
#let accent=rgb("#006965")
#let ochre=rgb("#9b4d11")
#let faint=rgb("#ccdde3")
#set page(paper:"a4",margin:(x:20mm,top:21mm,bottom:20mm),
  header:context [#set text(fill:accent,size:8.6pt)
    E8.3-F 等价解码 #h(1fr) ATG  /  08.4     ·     2026.12.16
    #v(-4pt)#line(length:100%,stroke:0.75pt+faint)],
  footer:context [#set text(size:8.5pt,fill:accent)
    公共优化关闭  /  固定原流 #h(1fr) #counter(page).display("1")])
#set text(font:("Libertinus Serif","Noto Sans CJK SC"),size:10.65pt,lang:"zh",region:"CN",fill:ink)
#set par(justify:true,leading:0.78em,spacing:1.02em)
#show heading: set block(sticky:true)
#show heading.where(level: 1): set text(fill:ink,size:17.3pt)
#show heading.where(level: 2): set text(fill:accent,size:13.7pt)
#show heading.where(level: 3): set text(fill:ink,size:11.6pt)
#show heading: set block(above:1em,below:0.56em)
#show strong: set text(fill:rgb("#064e52"))
#show link: set text(fill:rgb("#075b8e"))
#show math.equation.where(block:true): set text(size:10.55pt)
#show math.equation.where(block:true): set block(above:0.7em,below:0.7em)
#set table(stroke:0.45pt+faint,inset:4pt,fill:(_,y)=>if y==0 {rgb("#daeeee")} else if calc.rem(y,2)==0 {rgb("#f3f7fa")} else {white})
#show table: set text(size:8.6pt)
#show table: set par(justify:false,leading:0.53em)
#show raw: set text(font:("DejaVu Sans Mono","Noto Sans CJK SC"),size:7.8pt)
#show raw.where(block:true): set block(fill:rgb("#f1f6f9"),width:100%,inset:6pt,radius:3pt,breakable:true)
'''
cover=Path(__file__).with_name("front.typ").read_text()
def to_typst(f):
    s=f.read_text(encoding="utf-8")
    s=s.replace(r"\!", "").replace(r"\Big\Vert",r"\Vert").replace(r"\big(",r"\left(").replace(r"\big)",r"\right)")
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
    if f.name.startswith("04"):
        v="#set par(leading:0.68em,spacing:0.94em)\n"+v
    if f.name.startswith("02"):
        v=v.replace("== 三　重排短分支", "#pagebreak()\n== 三　重排短分支")
    if f.name.startswith("03"):
        v=v.replace("#strong[保留的路线。]", "#pagebreak()\n#strong[保留的路线。]")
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
        if name=="E84" and '--preview' in sys.argv:
            p.get_pixmap(matrix=pdf.Matrix(1.22,1.22)).save(str(temp/f'p{i+1}.png'))
    if bad:
        print(name,'layout to inspect',bad[:20])
    doc.close()
files=sorted(md.glob('[0-9][0-9]_*.md'))
parts=[to_typst(f) for f in files]
compile_file('E84',cover+'\n#pagebreak()\n'.join(parts))
