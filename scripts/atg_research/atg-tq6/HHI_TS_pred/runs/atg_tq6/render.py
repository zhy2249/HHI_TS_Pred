from base6 import *
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst, pymupdf as pdf,pypandoc
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=W6/'docs/experiments/atg_tq6'
output=W6.parent/'TQ6.pdf'
front=(V/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('熵编码信息复用与变换域重建','共享信息表示与跨模块重建').replace('TQ5','TQ6').replace('条件投影与参考反馈','低秩恢复与双路径核验').replace('历史轨迹复核','原生短窗')
front=front.replace('11.85pt','13.15pt').replace('0.71em','0.93em').replace('9.7pt','10.7pt').replace('inset:5pt','inset:6.4pt').replace('13.6pt','14.5pt').replace('size:17pt','size:19pt').replace('0.62em','0.83em')
front+=r'''
#page(header:none,footer:none)[
#v(10pt)
#text(size:11.5pt,fill:teal,weight:"bold")[TQ6    /    统一信息表示与视频编码]#h(1fr)#text(size:9pt)[2026.12.20]
#v(8pt)#line(length:100%,stroke:0.8pt+teal)
#v(24pt)
#text(size:25pt,weight:"bold")[共享信息表示与跨模块重建]
#v(7pt)
#text(size:14pt,fill:teal)[已为滤波计算的残差，能为变换块恢复贡献多少？]
#v(19pt)
#block(inset:(x:16pt,y:16pt),radius:3pt,width:100%,fill:rgb("#e8f3f1"))[
#text(size:12.6pt,weight:"bold")[SIR-4   /   六类查询与两种恢复方式]
#v(6pt)
已解码的最后非零位置决定哪些块可以借用残差方向，哪些块需要重新变换。共享的方向确有可测价值，但大部分短窗收益来自恢复方法本身。
]
#v(20pt)
#text(size:12pt,fill:teal,weight:"bold")[同一版 S1，三个直接对照]
#v(6pt)
#text(size:9.4pt)[低延时三帧开发窗，两个片名四点。横条表示 6:1:1 BD-rate 节省量。]
#v(15pt)
#let bars(label,b,c)=grid(columns:(105pt,1fr,64pt),gutter:7pt,align:left+horizon,text(size:10.2pt)[#label],rect(width:(b * 1000pt),height:13pt,fill:c,stroke:none),text(size:10.2pt,fill:c)[−#b%])
#bars("原始 Current",0.27542,blue)
#v(12pt)
#bars("独立亮度方向 S2",0.02363,teal)
#v(12pt)
#bars("上一轮 F5",0.00306,blue)
#v(19pt)
#text(size:11pt)[三个数对应不同的对照。直接对 S2 的结果一片改善、一片略退。相对 F5 接近持平。]
#v(15pt)
#block(inset:(x:13pt,y:11pt),radius:3pt,width:100%,fill:rgb("#f2f5f6"))[
#text(size:11.5pt)[*交叉核验*　固定两条历史、仅改变当帧输出的条件曲线平均为 −0.00399%。复用避免了 12,971 次重复反量化和逆变换，但短窗 CPU 结果尚未确认提速。]
]
#v(1fr)
#text(size:9pt,fill:teal)[推导与构造    /    轨迹复核    /    原生反馈    /    迁移单点    /    未进行正式全帧测试]
]
'''
def convert(md):
    text=md.read_text()
    ret=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=text,text=True,capture_output=True,check=True)
    if ret.stderr:print(md.name,ret.stderr[:450])
    r=re.sub(r'^<[^<>]+>\n','',ret.stdout,flags=re.M)
    return r.replace('sect.big','⋂').replace('diameter','∅').replace('dot.circle','⊙').replace('times.circle','⊗').replace('plus.circle','⊕')
files=sorted(doc.glob('[0-9]*.md'))
source=front+''.join('\n#pagebreak(weak:true)\n'+convert(q) for q in files)
synced(F/'report.typ',source)
try:typst.compile(str(F/'report.typ'),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
except Exception as err:print(getattr(err,'diagnostic',str(err))[:1300]);raise
f=pdf.open(output)
print('documents',len(files),'pages',len(f),'bookmarks',len(f.get_toc()))
bad=[]
for i,pag in enumerate(f):
    a=[t for t in pag.get_text('blocks') if t[1]>40 and t[1]<796]
    over=[(round(t[2]),t[4][:30])for t in a if t[2]>555 or t[0]<38]
    if not a or over or '\ufffd'in pag.get_text():bad.append([i+1,over])
    print(i+1,len(pag.get_text()),a[0][4][:25]if a else '',round(max(t[3]for t in a))if a else '')
    pag.get_pixmap(matrix=pdf.Matrix(.88,.88)).save(str(F/f'page{i+1}.png'))
print('problems',bad)
