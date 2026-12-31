from pathlib import Path as P
import sys,re,subprocess
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent
U=F.parents[1]
doc=U/'docs/experiments/atg_sir_c'
output=U.parent/'SIR-C.pdf'
def synced(p,s):p.write_text(s)
pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(F.parent/'sir_b_notes/report.typ').read_text().split('#page(header:none')[0]
front=front.replace('共享状态、区间选择与稳定收益条件','跨事件整数状态与码长保护').replace('SIR-B','SIR-C').replace('系数表示与条件预测','跨事件余量与模型选择').replace('12.8pt','12.9pt')
front+=r'''
#page(header:none,footer:none)[
#v(8pt)
#text(size:11pt,fill:teal,weight:"bold")[SIR-C     /     统一信息表示与视频编码]#h(1fr)#text(size:9pt)[2026.12.21]
#v(10pt)#line(length:100%,stroke:0.85pt+teal)
#v(23pt)
#text(size:24.5pt,weight:"bold")[跨事件整数状态与码长保护]
#v(9pt)
#text(size:13pt,fill:teal)[怎样把不足一位的概率改善保留到后续编码事件？]
#v(19pt)
#block(inset:14pt,radius:3pt,width:100%,fill:rgb("#e5f3ee"))[
#text(size:12.8pt,weight:"bold")[推荐保留 C3-R   /   一份整数状态承担四项任务]
#v(6pt)
用三个正整数同时表示预测权重、算术容量、候选价格和可兑现的余量。固定语义路径、独立终止时，每条子流对齐前的原始载荷至多比参考多一位。
]
#v(18pt)
#let card(n,h,c)=block(inset:11pt,width:100%,radius:3pt,fill:rgb("#f0f4f7"))[
#text(size:10pt,fill:teal,weight:"bold")[#n]
#v(5pt)#text(size:11pt,weight:"bold")[#h]
#v(5pt)#text(size:10pt)[#c]]
#grid(columns:(1fr,1fr),gutter:11pt,
card("路线 A","旁路首位的集合表示","由 Rice 映射确定短幅值集合。组重量和位置共用同一份排名。"),
card("路线 B → C","延迟兑现与有界整数份额","允许旧宽度与实际宽度分离。在共同边界结算小数收益。"))
#v(18pt)
#text(size:12.6pt,fill:teal,weight:"bold")[阅读重点]
#v(6pt)
#text(size:11pt)[第 8～12 节给出主构造、整除不变量与结算证明。第 18～21 节隔离旧强模型的贡献。第 22～25 节给出保护和重启规则。附录列出执行顺序、方向切换和搜索边界。]
#v(19pt)
#line(length:100%,stroke:0.6pt+light)
#text(size:11pt,weight:"bold",fill:teal)[阶段结论　已确认部分研究边界，仍未证明稳定新增收益。]
#v(1fr)
#text(size:9pt,fill:teal)[静态源码核对    /    理论推导与手算    /    无新轨迹、算法仿真或编解码实验]
]
'''
front+=r"""
#pagebreak(weak:true)
#heading(level:1)[理论路径与证据范围]
#text(size:12pt)[阅读时先判断问题属于原始移位、封装后总长度还是整机时间。三个量分别需要不同的证据。]
#v(12pt)
#let stage(title,body,num)=grid(columns:(43pt,1fr),gutter:11pt,
text(fill:teal,size:11pt,weight:"bold")[#num],
block(width:100%,inset:(bottom:9pt))[
#text(size:13pt,weight:"bold")[#title]
#v(4pt)
#text(size:10.7pt)[#body]
#line(length:100%,stroke:0.4pt+light)])
#stage("旧规则的损失","按动作能否共同恢复以及原区间是否必须立即归还，区分信息损失和整数损失。","1–3")
#stage("两个竞争方案","旁路首位的集合表示与常规区间重构。分析可逆性、覆盖范围和结构反例。","4–7")
#stage("用整数份额承担多个任务","推导整数分配、位宽、取整损失和终止释放。第 16 节给出手算示例。","8–16")
#stage("整条码流的费用","核算封装和旧强模型的条件保证。第 20 节单独解释为何不能把它当成新增收益。","17–21")
#stage("受保护版本 C3-R","优先保护参考份额，证明原始一位界，推导重启条件、输入覆盖和实现限制。","22–28")
#stage("技术判断","与等价旧实现及其他规范性机制比较。给出不可辨识的量和最小必要证据。","29–32")
#stage("可执行定义与边界","推荐规则、交错内容、搜索排除条件、按需更新和解析门槛。","A–E")
#v(10pt)
#block(inset:11pt,width:100%,radius:3pt,fill:rgb("#e7f3f1"))[
#text(size:11pt)[*建议先读*　第 16、20、23、29、32 节。术语“每子流一位”只约束同一语义路径的原始载荷，不能覆盖对齐、头部、零字与时间。]]
"""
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
