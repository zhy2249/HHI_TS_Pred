#page(header:none,footer:none)[
  #v(7mm)
  #text(fill:accent,size:11pt,weight:"bold")[第八阶段   /   从 E4.1 的历史地址到解码路径信息]
  #v(3mm)
  #line(length:100%,stroke:1.1pt+accent)
  #v(11mm)
  #text(size:24.5pt,weight:"bold")[编码路径中的隐含信息与跨上下文预测]
  #v(3mm)
  #text(size:13.6pt,fill:accent)[分支选择、共同预测与整数码长的理论和实证]
  #v(12mm)
  #block(inset:6mm,width:100%,fill:rgb("#eff6f5"),radius:4pt)[
    #text(size:11pt,weight:"bold",fill:accent)[一个旧符号地址，为什么能预示下一个变换请求？]
    #v(3mm)
    #grid(columns:(1fr,1fr),gutter:5mm,
      block(fill:white,radius:3pt,inset:4mm)[
        #text(fill:ink,size:10pt,weight:"bold")[同一 CU　/　前一 TU]
        #v(2mm)
        #text(size:9.6pt)[已有最后非零位置，满足累计使能条件。完成系数和延迟符号编码。]
        #v(2mm)
        #text(fill:accent,size:9.5pt,weight:"bold")[留下 SignPredFlag 地址]
      ],
      block(fill:white,radius:3pt,inset:4mm)[
        #text(fill:ink,size:10pt,weight:"bold")[同一 CU　/　当前 TU]
        #v(2mm)
        #text(size:9.6pt)[SBT 无残差，许多局部语法被跳过。累计条件仍可能允许 LFNST。]
        #v(2mm)
        #text(fill:ochre,size:9.5pt,weight:"bold")[当前请求 LFNSTIdxInter]
      ])
    #v(2mm)
    #text(size:9.7pt)[主留出中，最近四次常规访问含延迟符号的 495 次该首位请求，全部落在 541 个空残差事件中。E8 读取当前 TU 的直接条件，仍为例外留出非零区间。]
  ]
  #v(9mm)
  #grid(columns:(1fr,1fr),gutter:6mm,
    [#text(size:24pt,fill:accent,weight:"bold")[0.5098%] \
     #text(size:10pt)[主留出中 E8 相对 Current 少写的位数比例]],
    [#text(size:24pt,fill:accent,weight:"bold")[0.2338%] \
     #text(size:10pt)[主留出中 E8 相对 E4.1 再少写的位数比例]])
  #v(5mm)
  #text(size:9.7pt)[LB_HIGH 既有码流，两个拟合与开发均未使用的片名。每个片名取 QP27、QP37 两个短窗，每点 8 个图像单元。模型预置，计入等价版本通知。固定决策，不作 BD-rate 外推。]
  #v(1fr)
  #line(length:100%,stroke:0.55pt+faint)
  #text(size:9pt,fill:accent)[研究稿     ·     2026 年 12 月 15 日 #h(1fr) E8    /    PATH INFORMATION]
]
#outline(title:[分卷目录],depth:1,indent:auto)
#v(2mm)
#text(fill:accent,weight:"bold")[各个短窗中 E8 相对 E4.1 的额外节省]
#block(width:100%,height:82mm,inset:4mm,radius:4pt,fill:rgb("#f7fafb"))[
  #set text(size:9pt)
  #let x(t)=(38+212*t)*1mm
  #let data=__DATA__
  #let names=("RaceHorsesC","FourPeople","BasketballDrill","PartyScene","BQMall","Johnny","KristenAndSara")
  #place(top+left,dx:103mm,text(fill:accent,size:8.4pt)[●  QP27])
  #place(top+left,dx:126mm,text(fill:ochre,size:8.4pt)[●  QP37])
  #for i in range(6) {
    let xx=x(i*0.1)
    place(top+left,line(start:(xx,6mm),end:(xx,65mm),stroke:0.65pt+faint))
    place(top+left,dx:xx - 3mm,dy:66mm,text(size:8pt,str(i/10)+"%"))
  }
  #for (i,pts) in data.enumerate() {
    let y=(10+i*8+if i > 1 {3} else {0})*1mm
    let a=x(pts.first())
    let b=x(pts.last())
    place(top+left,dy:y - 1.7mm,text(weight:if i < 2 {"bold"} else {"regular"},names.at(i)))
    place(top+left,line(start:(a,y - 0.65mm),end:(b,y+0.65mm),stroke:0.9pt+rgb("#748e96")))
    place(top+left,dx:a - 1mm,dy:y - 1.65mm,circle(radius:1mm,fill:accent))
    place(top+left,dx:b - 1mm,dy:y - 0.35mm,circle(radius:1mm,fill:ochre))
  }
  #place(top+left,dy:23mm,line(length:100%,stroke:0.6pt+rgb("#afc5cd")))
  #place(top+left,dy:72mm,text(fill:ink,size:8.2pt)[上方为主留出，下方为同片异段。横坐标越大，固定路径上再减少的位数比例越高。])
]
#v(2mm)
#text(size:9.65pt)[理论读者可从证明卷二的 D2、E1 和证明卷三的 F1 进入。算法与验证读者可先查方法卷、实证卷和候选卷。独立观察、重新拟合和冻结后对照的边界见复核卷。]
#pagebreak()
