from base6 import *
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst, pymupdf as pdf,pypandoc
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=W6/'docs/experiments/atg_tq6_pd'
output=W6.parent/'TQ6-PD.pdf'
front=(F/'report.typ').read_text().split('#page(header:none')[0].replace('共享信息表示与跨模块重建','预测分歧驱动的自适应变换').replace('TQ6','TQ6-PD').replace('2026.12.20','2026.12.21').replace('低秩恢复与双路径核验','可恢复的变换选择').replace('原生短窗','已有码流只读观察').replace('13.15pt','12.75pt').replace('0.93em','0.82em')
F=P(__file__).resolve().parent
front+=r'''
#page(header:none,footer:none)[
#v(8pt)#text(size:11.3pt,fill:teal,weight:"bold")[TQ6-PD    /    统一信息表示与视频编码]#h(1fr)#text(size:9pt)[2026.12.21]
#v(10pt)#line(length:100%,stroke:0.8pt+teal)
#v(22pt)
#text(size:24pt,weight:"bold")[预测分歧驱动的自适应变换]
#v(8pt)
#text(size:14pt,fill:teal)[量化字能否让解码器恢复最有价值的方向？]
#v(19pt)
#block(inset:14pt,radius:3pt,width:100%,fill:rgb("#e7f3f1"))[
#text(size:12.5pt,weight:"bold")[先保留原方向，只有少数量化字触发反射]
#v(6pt)
真实双向分歧的覆盖有限。由预测块的微位移生成方向，并把大部分类别留给原变换，能减少强制改选的代价。三个较长窗口都有小幅局部改善，尚未验证实际 BD-rate。
]
#v(18pt)
#text(size:12pt,fill:teal,weight:"bold")[每项均使用原选可分离变换族，四状态依赖量化]
#v(6pt)
#text(size:10.1pt)[整段码量归一化的局部等效节省，单位为 %。深色为预测方向，浅色为同功率相位对照。]
#v(14pt)
#let pair(label,x,y)=grid(columns:(138pt,1fr,59pt),gutter:5pt,align:left+horizon,text(size:10pt)[#label],stack(dir:ttb,spacing:4pt,rect(width:(x*5500pt),height:11pt,fill:teal,stroke:none),rect(width:(y*5500pt),height:8pt,fill:rgb("#a6c2c9"),stroke:none)),stack(dir:ttb,spacing:3pt,text(size:9pt,fill:teal)[#x],text(size:9pt,fill:blue)[#y]))
#pair("KristenAndSara · LB32",0.02056,0.00475)
#v(13pt)#pair("PartyScene · LB32",0.04333,0.02525)
#v(13pt)#pair("PartyScene · RA33",0.02424,0.01602)
#v(20pt)
#block(inset:13pt,radius:3pt,width:100%,fill:rgb("#f3f5f7"))[
#text(size:10.8pt)[*适用范围*　9 条已有 Current 码流，合计 115 帧全部通过校验。主分析采用 QP32 的 3 个窗口。当前只做推导和离线计价，未修改正式源码，未重新编码。]
]
#v(1fr)
#text(size:9pt,fill:teal)[共享信息    /    角度传输价格    /    隐式恢复    /    正反例与后续验证条件]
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
