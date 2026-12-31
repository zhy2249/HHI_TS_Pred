from ref import *
s=(T4/'render.py').read_text()
s=s.replace('TQ4','DQ').replace('变换量化结构与率失真优化','依赖量化的路径保留与真实代价').replace('重建集合和编码选择','同状态合并与重新计价').replace('从首个非零级的暴露条件到可传输的重建规则','从一次被丢弃的转移，判断可回收空间与解码端边界')
s=s[:s.index('在四段开发窗口')] +r'''当前 DQ 的中途合并确实会淘汰更好的表示。四段主样本中，单次中途替换的增量约 0.111%，与终态重排的约 0.108% 相近。这个机会可以先在编码器内验证。
]
#v(15pt)
#text(size:11.8pt,weight:"bold")[每个块多复查几条才值得]
#v(9pt)
#let pair(n,b,d) = grid(columns:(60pt,255pt,1fr),align:left+horizon,gutter:8pt,
  text(size:10pt)[#n 条],
  stack(dir:ttb,spacing:4pt,rect(width:(b*2.50pt),height:7pt,fill:blue,stroke:none),rect(width:(d*2.50pt),height:7pt,fill:teal,stroke:none)),
  stack(dir:ttb,spacing:3pt,text(size:9pt,fill:blue)[#b%],text(size:9pt,fill:teal)[#d%]))
#grid(columns:1,gutter:10pt,pair(1,46.8,57.2),pair(2,66.8,68.1),pair(4,82.6,75.1),pair(8,92.1,88.3),pair(16,95.6,96.0))
#v(9pt)
#text(fill:blue,size:9pt)[蓝色　主分析四点] #h(22pt)#text(fill:teal,size:9pt)[绿色　追加验证两点]
#v(6pt)
#text(size:9pt)[显示单次中途替换节省的回收比例，已先重排终态和最后一列。]
#v(18pt)
#grid(columns:(75pt,1fr),gutter:10pt,
text(fill:teal)[第 1–3 节],[真实入口、被丢弃的边与安全合并条件],
text(fill:teal)[第 4–6 节],[收益拆分、复查预算、翻盘的实际原因],
text(fill:teal)[第 7–9 节],[共同出口构造、隐藏符号的费用和后续方向])
#v(1fr)
#text(size:9pt,fill:teal)[三帧诊断    /    仅作局部等效码量分析，未测 BD-rate]
]
''' +s[s.index("'''\ndef convert"):]
(R/'render.py').write_text(s)
