from data import *
s=(R.parent/'atg_tq2/render_tq2.py').read_text()
s=s[:s.index('#page(header:none')]+'''#page(header:none,footer:none)[
#v(15pt)
#text(fill:teal,size:11pt,weight:"bold")[TQ2    /    变换系数表示与量化] #h(1fr) #text(size:9pt)[2026.12.19]
#v(5pt)#line(length:100%,stroke:1.1pt+teal)
#v(20pt)
#text(size:25pt,weight:"bold")[依赖量化中的可恢复选择]
#v(7pt)
#text(size:13.4pt,fill:teal)[两位校验的几何极限与相位约束下的联合反量化]
#v(24pt)
#block(width:100%,inset:13pt,fill:rgb("#ecf5f4"),radius:4pt)[
#text(size:12pt,weight:"bold")[一个可以验证的问题] \\
如果不另外传输量化器初态，解码器仅从幅值奇偶可以恢复哪些重建选择？若整条路径不适合切换，能否只在同一块内部重新分配部分重建量？
]
#v(16pt)
#text(size:12pt,weight:"bold")[固定非零支撑上，最优最小平方距离随支撑大小的变化]
#v(7pt)
#let band(name,v)=grid(columns:(78pt,1fr),gutter:5pt,align:(left+horizon),text(size:9.8pt)[#name],stack(dir:ltr,spacing:6pt,rect(height:11pt,width:v*28pt,fill:if v==4 {blue}else{teal},stroke:none),text(size:10pt,weight:"bold")[#v]))
#band("1–7 个",4)
#v(5pt)
#band("8–10 个",5)
#v(5pt)
#band("11–12 个",6)
#v(5pt)
#band("13–14 个",7)
#v(5pt)
#band("15–16 个",8)
#v(5pt)
#band("17 个起",9)
#v(4pt)
#text(fill:blue,size:9pt)[四状态、活动时钟和未缩放索引。零初态基准恒为 4。距离改善不直接对应节码量。]
#v(16pt)
#grid(columns:(67pt,1fr),gutter:9pt,
text(fill:teal)[第 1–4 节],[校验、扭转边界、三角归约、距离上限及等号构造。],
text(fill:teal)[第 5–8 节],[真实代价反例、幅值分配、整数实现与前缀选择。],
text(fill:teal)[第 9–10 节],[局部失真、两个原生短窗、适用边界与工程复现。])
#v(1fr)
#line(length:100%,stroke:0.6pt+light)
#text(size:9pt,fill:teal)[规范性研究原型 D1   /   独立的量化与重建规则   /   未做全帧测试]
]
''' + s[s.index("'''",s.index('#page(header:none')):]
s=s.replace('从等价表示到共享价差','依赖量化中的可恢复选择').replace('H8 独立阶段档案','相位约束下的联合反量化').replace('size:10.8pt','size:11pt')
s=s.replace('s=md.read_text()',r"""s=md.read_text().replace(r'\mathbf1',r'\mathbf{1}')""")
(R/'render.py').write_text(s)
