from pathlib import Path
s=Path('renderbase.py').read_text()
s=s[:s.index('#page(header:none')]+'''#page(header:none,footer:none)[
#v(15pt)
#text(fill:teal,size:11pt,weight:"bold")[TQ2   /   独立阶段档案] #h(1fr) #text(size:9pt)[2026.12.19]
#v(5pt)#line(length:100%,stroke:1.1pt+teal)
#v(24pt)
#text(size:25pt,weight:"bold")[从等价表示到共享价差]
#v(6pt)
#text(size:14pt,fill:teal)[H8 的数学依据、实现与短窗核验]
#v(28pt)
#block(width:100%,inset:14pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:11.8pt,weight:"bold")[范围] \\
固定编码决策和重建，改变划分、跳过、残差出现与最后非零位置的算术区间。下列数据不计入后续变换和量化研究。
]
#v(18pt)
#text(size:12pt,weight:"bold")[七片等权及类别平均] #h(1fr) #text(size:9pt)[相对重训练 Current，短窗固定路径重放]
#v(12pt)
#let bar(t,k,d)=grid(columns:(52pt,1fr),gutter:6pt,align:(left+horizon),text(size:10pt)[#t],stack(dir:ltr,spacing:5pt,rect(height:14pt,width:k*1pt,fill:teal,stroke:none),text(size:10pt,weight:"bold")[#d]))
#bar("Class C",170,"−0.499%")
#v(9pt)
#bar("Class E",270,"−0.792%")
#v(9pt)
#bar("七片",213,"−0.625%")
#v(24pt)
#text(size:12pt,weight:"bold")[复核路径]
#v(4pt)
#grid(columns:(65pt,1fr),gutter:10pt,
text(fill:teal)[第 1–2 节],[五位置联合量化的独立对照与结论边界。],
text(fill:teal)[第 3–5 节],[价差推导、实际编码规则、整数模型与权值量化证明。],
text(fill:teal)[第 6 节],[逐序列短窗成绩、原生一致性、代价与未验证项。])
#v(1fr)
#line(length:100%,stroke:0.6pt+light)
#text(size:9pt,fill:teal)[LB\\_HIGH   /   QP 22、27、32、37   /   非正式全帧测试   /   H8 · D398]
]
''' + s[s.index("'''",s.index('#page(header:none')):]
s=s.replace('TQ1','TQ2').replace('量化路径的等价、保留与选择','从等价表示到共享价差').replace('四状态依赖量化','H8 独立阶段档案').replace('size:11.15pt','size:10.8pt')
Path('render_tq2.py').write_text(s)
