from report_data import *
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst, pymupdf as pdf,pypandoc
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=D
output=here.parents[2]/'SIR-A.pdf'
front=(here/'report.typ').read_text().split('#page(header:none')[0].replace('预测分歧驱动的自适应变换','预测、变换、量化与熵编码的共享表示').replace('TQ6-PD','SIR-A').replace('可恢复的变换选择','一次计算与条件决策').replace('已有码流只读观察','归档分析').replace('12.75pt','12.8pt')
F=F8
front+=r'''
#page(header:none,footer:none)[
#v(9pt)#text(size:11pt,fill:teal,weight:"bold")[SIR-A    /    统一信息表示与视频编码]#h(1fr)#text(size:9pt)[2026.12.21]
#v(9pt)#line(length:100%,stroke:0.8pt+teal)
#v(23pt)
#text(size:22pt,weight:"bold")[预测、变换、量化与熵编码的共享表示]
#v(9pt)
#text(size:13pt,fill:teal)[一份计算能服务哪些决策，又能多省多少码率？]
#v(18pt)
#block(inset:14pt,radius:3pt,width:100%,fill:rgb("#e7f3f1"))[
#text(size:12.5pt,weight:"bold")[建议保留精确邻域统计，按阶段读取活动等级和候选价格]
#v(5pt)
入口先判断残差活跃程度。系数处理时复用已有的截断幅值和与非零数。编码器在相同可达状态下共用价格，保留各模块独立选择的能力。
]
#v(18pt)
#text(size:12pt,fill:teal,weight:"bold")[逻辑取值和改选价值分开计量]
#v(10pt)
#grid(columns:(1fr,1fr),gutter:13pt,
block(inset:12pt,fill:rgb("#f3f6f7"),radius:3pt)[#text(size:18pt,weight:"bold",fill:blue)[138,364 次]#v(5pt)已记录的普通系数邻域查询，打包计算均与旧记录相符。],
block(inset:12pt,fill:rgb("#f3f6f7"),radius:3pt)[#text(size:18pt,weight:"bold",fill:blue)[26.71%]#v(5pt)四行缓存可少取的原始系数比例，另须支付局部缓存读写。])
#v(20pt)
#text(size:11.8pt,weight:"bold")[共用价格后重新选择候选的局部价值]
#v(8pt)
#let bar(n,b,l)=grid(columns:(134pt,1fr,65pt),align:left+horizon,gutter:6pt,text(size:10pt)[#n],rect(width:b*85000pt,height:11pt,fill:teal,stroke:none),text(size:10pt,fill:teal)[#l])
#bar("KristenAndSara  LB32",0.002620,"0.002620%")
#v(8pt)#bar("PartyScene  LB32",0.001281,"0.001281%")
#v(8pt)#bar("PartyScene  RA33",0.001346,"0.001346%")
#v(14pt)
#text(size:10pt)[上图固定可选集合与价格口径，仅统计重新选择量化路径、预测修正和变换带来的等效节省，不含换价本身。]
#v(1fr)
#text(size:9pt,fill:teal)[理论推导    /    已有观测复核    /    代理价格    /    未重新编解码，未测实际 BD-rate]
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
