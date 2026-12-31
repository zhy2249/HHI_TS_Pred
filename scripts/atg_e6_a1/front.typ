#page(header:none,footer:none)[
  #v(6mm)
  #text(fill:accent,size:11pt,weight:"bold")[第六阶段   /   A1 变换系数编码专项研究]
  #v(4mm)
  #line(length:100%,stroke:1.3pt+accent)
  #v(13mm)
  #text(size:25pt,weight:"bold")[变换系数的无损表示与有限预测记忆]
  #v(3mm)
  #text(size:14.7pt,fill:accent)[信息何时可忘，有限状态下至少还要写多少位]
  #v(13mm)
  #block(width:100%,height:85mm,inset:6mm,radius:4pt,fill:rgb("#eff6f6"))[
    #set text(size:9.7pt)
    #let x(i) = (42+33*i)*1mm
    #let edge(i,j,z,c) = {
      place(top+left,line(start:(x(i),z),end:(x(j),z),stroke:1.5pt+c))
      for h in (i,j) {place(top+left,dx:x(h) - 1.3mm,dy:z - 1.3mm,circle(radius:1.3mm,fill:c))}
    }
    #let names(labels,z) = {
      for (i,a) in labels.enumerate() {place(top+left,dx:x(i) - 7mm,dy:z,box(width:14mm,align(center)[#a]))}
    }
    #place(top+left,dx:0mm,dy:1mm,text(weight:"bold",fill:accent)[先幅值，后符号])
    #names(("幅值 A","幅值 B","符号 A","符号 B"),1mm)
    #edge(0,2,11mm,accent)
    #edge(1,3,18mm,ochre)
    #place(top+left,line(start:(x(1)+16.5mm,7mm),end:(x(1)+16.5mm,21mm),stroke:(thickness:0.9pt,paint:ink,dash:"dashed")))
    #place(top+left,dy:23mm,text(fill:ink)[中间切口有两条依赖跨越。一位状态只能保留一条，整块最少需 3 位。])
    #place(top+left,dy:32mm,line(length:100%,stroke:0.8pt+faint))
    #place(top+left,dx:0mm,dy:37mm,text(weight:"bold",fill:accent)[幅值与符号交错])
    #names(("幅值 A","符号 A","幅值 B","符号 B"),37mm)
    #edge(0,1,47mm,accent)
    #edge(2,3,47mm,ochre)
    #place(top+left,dy:53mm,text(fill:ink)[每条依赖用完即释放。一位状态足以将整块代价降到 2 位。])
    #place(top+left,dy:63mm,block(width:156mm)[#text(fill:accent,size:8.5pt)[假设两个幅值标签独立公平，符号由各自标签确定。顺序事先约定，预测器不能回读。两种顺序的联合熵都是 2 位。]])
  ]
  #v(6mm)
  #set text(size:10.9pt)
  本文以已量化系数为固定输入，讨论完全恢复原系数的约束。遗忘只发生在预测辅助状态。研究覆盖连续切口、支撑计数、含噪校验和有限精度算术区间。
  #v(1fr)
  #line(length:100%,stroke:0.6pt+faint)
  #text(size:9pt,fill:accent)[专项理论研究稿     ·     2026 年 12 月 15 日 #h(1fr) E6   /   A1]
]
#outline(title:[分卷目录],depth:1,indent:auto)
#v(5mm)
#text(fill:accent,weight:"bold")[显著性图需要多少预测状态]
#block(width:100%,height:60mm,inset:4mm,radius:4pt,fill:rgb("#f6f8fa"))[
  #set text(size:9pt)
  #let x(t) = (9+17*t)*1mm
  #let y(t) = (40-8*t)*1mm
  #for u in (0,1,2,3,4,5) {
    place(top+left,line(start:(x(0),y(u)),end:(x(5),y(u)),stroke:0.55pt+faint))
    place(top+left,dx:2mm,dy:y(u) - 1.5mm,[#u])
    place(top+left,dx:x(u) - 1.2mm,dy:42mm,[#u])
  }
  #let pts=__POINTS__
  #for (j,p) in pts.enumerate() {
    if j>0 {
      let q=pts.at(j - 1)
      place(top+left,line(start:(x(q.first()),y(q.last())),end:(x(p.first()),y(p.last())),stroke:1.35pt+accent))
    }
    place(top+left,dx:x(p.first()) - 1.05mm,dy:y(p.last()) - 1.05mm,circle(radius:1.05mm,fill:accent))
  }
  #place(top+left,dy:48mm,dx:12mm,text(size:8pt)[横轴为寄存器位数，纵轴为整块额外理想位数])
  #place(top+left,dx:102mm,dy:1mm,block(width:57mm)[
    #text(fill:accent,weight:"bold")[256 个位置，64 个非零]
    #v(1mm)
    给定非零数且所有位置集合等可能。图中只保存计数余数，按精确组合数求条件概率。
    #v(1mm)
    4 位寄存器时整块多付约 0.152 位。完全消除多余费用需区分 65 个状态，即 7 位固定存储。
    #v(1mm)
    见显著性图卷 S 与复核卷。
  ])
]
#v(4mm)
#text(fill:accent,weight:"bold")[如何阅读]
#v(1mm)
关心扫描顺序，先看证明卷 B、C 和 E。关心显著性图，直接读 S1–S8。关心有限精度与实际价格，读 H2–H5 和复核卷第 3 节。
#v(2mm)
#text(size:9.7pt,fill:ochre)[模型中的位数与旧事件轨迹的实际子流位数分开报告。本文未进行视频重编码实验。]
#pagebreak()
