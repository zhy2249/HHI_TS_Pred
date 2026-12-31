#page(header:none,footer:none)[
  #v(6mm)
  #text(fill:accent,weight:"bold",size:11pt)[HHI  /  ATG  /  E8.5     ·     2026.12.16]
  #v(5mm)#line(length:100%,stroke:1pt+accent)
  #v(10mm)
  #text(size:24pt,weight:"bold")[低复杂度跨语法概率预测]
  #v(4mm)
  #text(size:14pt,fill:accent)[按语法分配计算、量化查表与有限预测记忆]
  #v(9mm)
  #block(width:100%,radius:4pt,fill:rgb("#eaf4f2"),inset:13pt)[
    #grid(columns:(1fr,1fr),gutter:12pt,
      [#text(weight:"bold",size:20pt,fill:accent)[−0.25122%]#linebreak() E85-B　均衡版],
      [#text(weight:"bold",size:20pt,fill:ink)[−0.28516%]#linebreak() E85-H　高收益版])
  ]
  #v(4mm)
  #text(size:10pt)[LB_HIGH 三帧原生四点。相对 E8.2 的 6:1:1 BD-rate，C/E 两个片名等权。]
  #v(6mm)
  #text(weight:"bold",size:12pt)[比同轮 Current 多用的解码 CPU 时间]
  #v(4mm)
  #for (name,k,clr) in (("三帧 · F2",5.87,ochre),("三帧 · B",2.45,accent),("三帧 · H",2.80,ink),("32 帧 · F2",4.82,ochre),("32 帧 · B",1.42,accent),("32 帧 · H",1.96,ink)) {
    grid(columns:(24%,59%,17%),align:horizon,
      text(size:10pt)[#name],
      block(fill:rgb("#e5ebef"),height:10pt,width:100%)[
        #place(left,block(fill:clr,width:(k/6.5)*100%,height:10pt))
        #place(left,dx:46.15385%,dy:-2pt,line(angle:90deg,length:14pt,stroke:1.1pt+rgb("#d78237")))
      ],align(right)[#text(size:10pt)[+#k%]])
    v(2.6mm)
  }
  #text(size:9.5pt,fill:ochre)[竖线为 +3% 目标。各组使用相同构建条件与处理器，关闭额外公共优化。]
  #v(7mm)
  #text(size:10.6pt)[保持搜索、量化和逐样本重建。两种主候选使用新的码流标记。32 帧码率来自冻结路径的整数写出，解码时间来自真实程序。未启动正式全帧测试。]
  #v(9mm)#line(length:100%,stroke:0.55pt+faint)
  #v(2mm)#text(size:9.6pt,fill:accent)[CP1　均衡版 B 与高收益版 H　　　 CP2　短扫描范围补偿 S]
]
