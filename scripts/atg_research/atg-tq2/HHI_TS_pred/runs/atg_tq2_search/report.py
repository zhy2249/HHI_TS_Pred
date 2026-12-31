from data import *
s=(R/'basepage.py').read_text()
s=s[:s.index('#page(header:none')]+'''#page(header:none,footer:none)[
#v(12pt)
#text(size:11.5pt,fill:teal,weight:"bold")[TQ2   /   变换与量化]#h(1fr)#text(size:9pt)[2026.12.19]
#v(6pt)#line(length:100%,stroke:0.8pt+teal)
#v(30pt)
#text(size:24pt,weight:"bold")[量化搜索与可恢复的变换方向]
#v(8pt)
#text(size:13pt,fill:teal)[D1 的整数最优性判据与 Z1 的支撑补全实验]
#v(22pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11pt,weight:"bold")[两项独立判断] \\
已知重建规则时，量化器要保留哪些候选？只知道部分系数时，解码器能恢复哪些重建方向？前者用代价证明筛选路径，后者用反射对称性排除无法确定的分量。
]
#v(20pt)
#text(size:12pt,weight:"bold")[四种频率奇偶标签中，哪些可以出现非零补充值]
#v(9pt)
#let squares(a,b)=grid(columns:(20pt,20pt),gutter:3pt,..range(4).map(i=>rect(width:20pt,height:20pt,radius:1pt,stroke:none,fill:if a.contains(i){blue}else if b.contains(i){teal}else{light})))
#grid(columns:3,gutter:16pt,align:center,
stack(dir:ttb,spacing:6pt,squares((0,),()),text(size:9pt)[只观察一种]),
stack(dir:ttb,spacing:6pt,squares((1,2),()),text(size:9pt)[只观察两种]),
stack(dir:ttb,spacing:6pt,squares((0,1,2),(3,)),text(size:9pt)[三种可以产生第四种]))
#v(10pt)
#text(size:9pt,fill:navy)[蓝色为已观察标签，灰色为强制零，绿色仅表示对称性允许。每格代表一种频率奇偶组合，不是单个系数。]
#v(19pt)
#grid(columns:(72pt,1fr),gutter:10pt,
text(fill:teal)[第 1–3 节],[整数阈值、三种顺序状态、精确求解和 HHI 候选复核。],
text(fill:teal)[第 4–6 节],[可恢复性、逐级投影、零量化区域与 Z1 整数算法。],
text(fill:teal)[第 7–8 节],[局部误差、原生编解码、限制及工程成本。])
#v(1fr)
#line(length:100%,stroke:0.6pt+light)
#text(size:9pt,fill:teal)[只报告已验证范围   /   真实单点不等同于等质量 BD-rate]
]
''' + s[s.index("'''",s.index('#page(header:none')):]
s=s.replace('依赖量化中的可恢复选择','量化搜索与可恢复的变换方向').replace('相位约束下的联合反量化','D1 搜索与 Z1 变换重建').replace('size:11pt,lang:', 'size:10.65pt,lang:')
(R/'render.py').write_text(s)
