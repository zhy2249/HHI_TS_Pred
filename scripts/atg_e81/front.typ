#page(header:none,footer:none)[
  #v(6mm)
  #text(size:11pt,fill:accent,weight:"bold")[HHI   /   ATG   /   E8.1   ·   2026.12.15]
  #v(6mm)
  #line(length:100%,stroke:1.1pt+accent)
  #v(12mm)
  #text(size:25pt,weight:"bold",fill:ink)[跨上下文预测的原生实现]
  #v(1.5mm)
  #text(size:17pt,weight:"bold",fill:accent)[路径信息、整数区间与实际码长]
  #v(11mm)
  #block(fill:rgb("#e9f4f3"),inset:13pt,width:100%,radius:3pt)[
    #grid(columns:(1fr,1fr,1fr),gutter:5pt,
      [#text(size:17pt,weight:"bold",fill:accent)[−0.61264%] #linebreak() 对 Current],
      [#text(size:17pt,weight:"bold",fill:accent)[−0.29961%] #linebreak() 对 E4.1],
      [#text(size:17pt,weight:"bold",fill:accent)[−0.02699%] #linebreak() 对 E8-P])
  ]
  #v(3mm)
  #text(size:10.5pt)[E8.1 固定模型 · LB_HIGH · 6:1:1 BD-rate · 每个参考分别积分]
  #v(10mm)
  #text(size:12pt,weight:"bold")[两条新位置曲线相对 E4.1 的降幅]
  #v(2mm)
  #for (name,rate) in (("RaceHorsesC",0.19640),("FourPeople",0.40282)) {
    grid(columns:(26%,54%,20%),align:horizon,
      text(size:10pt)[#name],
      block(fill:rgb("#e8edef"),height:11pt,width:100%)[#block(width:(rate/0.45)*100%,height:11pt,fill:accent)[]],
      align(right)[#text(size:10pt)[#rate%]])
    v(3mm)
  }
  #v(5mm)
  #text(size:10pt)[每点连续三帧。两个片名，四个 QP，四种原生模式，共 32 个独立编码点。96 帧重建通过核对。完整测试集与全帧效果尚未测量。]
  #v(9mm)
  #line(length:100%,stroke:0.6pt+faint)
  #v(4mm)
  #text(size:10pt,fill:accent,weight:"bold")[阅读顺序]
  #v(1mm)
  01　主结论与复杂度　　02　预测对象与模型　　03　整数混合与证明 \
  04　短窗证据与消融　　05　构建复核与脚本需求交接
]
