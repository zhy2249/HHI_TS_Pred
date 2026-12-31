from base import *
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst, pymupdf as pdf,pypandoc
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
doc=U/'docs/experiments/atg_tq5'
output=U.parent/'TQ5.pdf'
front=(J/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('变换量化结构与率失真优化','熵编码信息复用与变换域重建').replace('TQ4','TQ5').replace('重建集合和编码选择','条件投影与参考反馈').replace('12.55pt','11.85pt').replace('0.83em','0.71em').replace('10pt)','9.7pt)')
front+=r'''
#page(header:none,footer:none)[
#v(12pt)
#text(size:11.5pt,fill:teal,weight:"bold")[TQ5   /   统一信息表示与视频编码]#h(1fr)#text(size:9pt)[2026.12.20]
#v(8pt)#line(length:100%,stroke:0.8pt+teal)
#v(27pt)
#text(size:24pt,weight:"bold")[熵编码信息复用与变换域重建]
#v(8pt)
#text(size:14pt,fill:teal)[怎样利用显著性概率，判断滤波后的细节该补回多少]
#v(19pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:12pt,weight:"bold")[同一个重建规则，两种作用范围]
#v(6pt)
仅修改输出亮度，参考图不变。或在图像编码结束后写回参考图，让后续预测和模式决策看到不同的输入。
]
#v(23pt)
#text(size:12.5pt,fill:teal,weight:"bold")[对 J3-Add 的新增 6:1:1 BD-rate]
#v(5pt)
#text(size:9.5pt)[下列三项均使用同一组三帧开发窗口，负值表示节码。]
#v(15pt)
#let bars(name,b,c)=grid(columns:(90pt,1fr,56pt),gutter:8pt,align:left+horizon,text(size:10pt)[#name],rect(width:(-b*720pt),height:13pt,fill:c,stroke:none),text(size:10pt,fill:c)[#b%])
#bars("F1 仅输出",-0.09906,blue)
#v(10pt)
#bars("F3 写回参考",-0.28333,teal)
#v(10pt)
#bars("F5 取消概率标记",-0.28861,blue)
#v(17pt)
#text(size:10pt)[RaceHorsesC、FourPeople，LB_HIGH。各三个连续帧、四个 QP。对照为原始冻结 J3-Add，不把既有熵编码收益计入新增贡献。]
#v(13pt)
#block(inset:(x:12pt,y:11pt),radius:3pt,width:100%,fill:rgb("#f5f6f5"))[
#text(size:10.7pt)[*外推边界*　不同片名的 32 帧验证只测了输出型方案，F1 相对 J3-Add 为 −0.01269%。反馈版本还需跨片名和较长窗口验证。F3 直接对 F5 为 +0.00567%，原概率标记没有体现可确认的反馈优势。]
]
#v(1fr)
#text(size:9pt,fill:teal)[数学推导    /    实际编解码验证    /    短窗开发数据    /    未开展正式全帧测试]
]
'''
def convert(md):
    text=md.read_text()
    ret=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=text,text=True,capture_output=True,check=True)
    if ret.stderr:print(md.name,ret.stderr[:450])
    r=re.sub(r'^<[^<>]+>\n','',ret.stdout,flags=re.M)
    return r.replace('dot.circle','⊙').replace('times.circle','⊗').replace('plus.circle','⊕')
files=sorted(doc.glob('[0-9]*.md'))
source=front+''.join('\n#pagebreak(weak:true)\n'+convert(q) for q in files)
synced(V/'report.typ',source)
try:typst.compile(str(V/'report.typ'),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
except Exception as err:print(getattr(err,'diagnostic',str(err))[:1300]);raise
f=pdf.open(output)
print('documents',len(files),'pages',len(f),'bookmarks',len(f.get_toc()))
bad=[]
for i,pag in enumerate(f):
    a=[t for t in pag.get_text('blocks') if t[1]>40 and t[1]<796]
    over=[(round(t[2]),t[4][:30])for t in a if t[2]>555 or t[0]<38]
    if not a or over or '\ufffd'in pag.get_text():bad.append([i+1,over])
    print(i+1,len(pag.get_text()),a[0][4][:25]if a else '',round(max(t[3]for t in a))if a else '')
    pag.get_pixmap(matrix=pdf.Matrix(.88,.88)).save(str(V/f'page{i+1}.png'))
print('problems',bad)
