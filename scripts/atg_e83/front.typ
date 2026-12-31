#page(header:none,footer:none)[
  #v(6mm)
  #text(fill:accent,weight:"bold",size:11pt)[HHI   /   ATG   /   E8.3     ·     2026.12.16]
  #v(4mm)
  #line(length:100%,stroke:1pt+accent)
  #v(9mm)
  #text(size:24pt,weight:"bold")[接触边的频率覆盖与跨语法预测]
  #v(4mm)
  #text(size:14pt,fill:accent)[固定编码决策下的概率修正与因果校准]
  #v(10mm)
  #block(width:100%,radius:4pt,fill:rgb("#eaf4f2"),inset:12pt)[
    #grid(columns:(1fr,1fr),gutter:12pt,
      [#text(weight:"bold",size:21pt,fill:accent)[−0.24324%] #linebreak() E8.3-F　完整版],
      [#text(weight:"bold",size:21pt,fill:accent)[−0.22243%] #linebreak() E8.3-L　轻量版])
  ]
  #v(4mm)
  #text(size:10pt)[相对 E8.2 的 6:1:1 BD-rate。LB_HIGH，两条序列等权，每条三帧、四个 QP。]
  #v(7mm)
  #text(weight:"bold",size:12pt)[分片名码率节省幅度]
  #v(4mm)
  #for (name,k,clr) in (("RaceHorsesC · F",0.16025,accent),("RaceHorsesC · L",0.14203,ink),("FourPeople · F",0.32624,accent),("FourPeople · L",0.30283,ink)) {
    grid(columns:(26%,55%,19%),align:horizon,
      text(size:10pt)[#name],
      block(fill:rgb("#e5ebef"),height:10pt,width:100%)[
        #place(left,block(fill:clr,width:(k/0.35)*100%,height:10pt))
        #place(left,dx:57.14286%,dy:-2pt,line(angle:90deg,length:14pt,stroke:1pt+ochre))
      ],align(right)[#text(size:10pt)[#k%]])
    v(3mm)
  }
  #text(size:9.4pt,fill:ochre)[竖线为 0.20% 节省目标。两版均在 FourPeople 超过目标，在 RaceHorsesC 低于目标。]
  #v(8mm)
  #text(size:11pt)[40 个原生编码点的重建一致。八点同核解码 CPU 时间为 Current 的 105.77% 和 105.21%，均高于 105%。本报告记录短窗证据与复核条件，尚未启动正式全帧测试。]
  #v(10mm)
  #line(length:100%,stroke:0.55pt+faint)
  #v(2mm)
  #text(size:10pt,fill:accent)[01　结论与时间　　02　接触边　　03　整数校准　　04　机制验证　　05　交付与复核]
]
