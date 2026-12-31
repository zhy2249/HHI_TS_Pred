#page(header:none,footer:none)[
  #v(6mm)
  #text(fill:accent,weight:"bold",size:11pt)[HHI  /  ATG  /  E8.4     ·     2026.12.16]
  #v(5mm)
  #line(length:100%,stroke:1pt+accent)
  #v(10mm)
  #text(size:25pt,weight:"bold")[E8.3-F 的等价解码加速]
  #v(4mm)
  #text(size:14pt,fill:accent)[F2　整数反查、条件树重排与同核复测]
  #v(9mm)
  #block(width:100%,radius:4pt,fill:rgb("#eaf4f2"),inset:13pt)[
    #grid(columns:(1fr,1fr),gutter:12pt,
      [#text(weight:"bold",size:20pt,fill:accent)[104.43%] #linebreak() 32 帧八点 · 同轮混排],
      [#text(weight:"bold",size:20pt,fill:ochre)[105.60%] #linebreak() 三帧八点 · 原主测])
  ]
  #v(4mm)
  #text(size:10.3pt)[Current = 100%。各程序关闭公共优化。J1 和 F2 解码同一批原始 F 码流。]
  #v(7mm)
  #text(weight:"bold",size:12.2pt)[比同轮 Current 多用的 CPU 时间]
  #v(4mm)
  #for (name,k,clr) in (("三帧 · J1",5.72,ink),("三帧 · F2",5.60,ochre),("32 帧 · J1",5.41,ink),("32 帧 · F2",4.43,accent)) {
    grid(columns:(24%,59%,17%),align:horizon,
      text(size:10pt)[#name],
      block(fill:rgb("#e5ebef"),height:10pt,width:100%)[
        #place(left,block(fill:clr,width:(k/6.5)*100%,height:10pt))
        #place(left,dx:76.92308%,dy:-2pt,line(angle:90deg,length:14pt,stroke:1pt+rgb("#d78237")))
      ],align(right)[#text(size:10pt)[+#k%]])
    v(3mm)
  }
  #text(size:9.5pt,fill:ochre)[竖线为 +5% 目标。32 帧汇总进入目标，三帧仍有缺口。两组均未达到 +3%。]
  #v(8mm)
  #text(size:11pt)[90 份原码流、1,425 帧逐帧哈希通过，F2 与原始 F 的重建一致。仅对一个三帧点复核编码端字节。没有开展正式全帧测试。]
  #v(11mm)
  #line(length:100%,stroke:0.55pt+faint)
  #v(3mm)
  #text(size:10pt,fill:accent)[01　时间与波动　　 02　整数等价性　　 03　筛选与反例　　 04　构建与复核]
]
