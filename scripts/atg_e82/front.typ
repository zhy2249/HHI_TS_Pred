#page(header:none,footer:none)[
  #v(7mm)
  #text(fill:accent,weight:"bold",size:11pt)[HHI   /   ATG   /   E8.2     ·     2026.12.15]
  #v(5mm)
  #line(length:100%,stroke:1pt+accent)
  #v(10mm)
  #text(size:26pt,weight:"bold")[E8.1 解码时间优化]
  #v(3mm)
  #text(size:15.5pt,fill:accent)[固定码流下的等价执行与同核复测]
  #v(11mm)
  #block(width:100%,radius:4pt,fill:rgb("#eaf4f2"),inset:12pt)[
    #grid(columns:(1fr,1fr),gutter:12pt,
      [#text(weight:"bold",size:20pt,fill:accent)[103.69%] #linebreak() 八个三帧点 · 十轮],
      [#text(weight:"bold",size:20pt,fill:accent)[104.97%] #linebreak() 四个 32 帧点 · 五轮])
  ]
  #v(5mm)
  #text(size:10pt)[Current = 100%。先取各点 CPU 时间中位数，再分别求和并相除。]
  #v(7mm)
  #text(weight:"bold",size:12pt)[相对 Current 增加的 CPU 时间]
  #v(4mm)
  #for (name,k,clr) in (("三帧 · 原分支",5.21,ink),("三帧 · S2",3.69,accent),("32 帧 · 原分支",6.68,ink),("32 帧 · S2",4.97,accent)) {
    grid(columns:(25%,56%,19%),align:horizon,
      text(size:10pt)[#name],
      block(fill:rgb("#e5ebef"),height:10pt,width:100%)[
        #place(left,block(fill:clr,width:(k/7)*100%,height:10pt))
        #place(left,dx:71.42857%,dy:-2pt,line(angle:90deg,length:14pt,stroke:1pt+ochre))
      ],align(right)[#text(size:10pt)[+#k%]])
    v(3mm)
  }
  #text(size:9pt,fill:ochre)[竖线表示 +5% 门槛。长片段汇总接近门槛，个别点仍高于门槛。]
  #v(9mm)
  #text(size:11pt)[S2 读取原有 0xe811 码流。12 组、152 帧重建逐字节一致。未精简模型，未改变编码决策，未开展正式全帧测试。]
  #v(11mm)
  #line(length:100%,stroke:0.55pt+faint)
  #v(2mm)
  #text(size:10pt,fill:accent)[01　配对结果和波动　　02　热点与等价推导　　03　公共初始化　　04　复核与交付]
]
