#page(header:none,footer:none)[
  #v(5mm)
  #text(fill:accent,size:11pt,weight:"bold")[第七阶段   /   A1 变换系数编码专项研究]
  #v(4mm)
  #line(length:100%,stroke:1.3pt+accent)
  #v(10mm)
  #text(size:26pt,weight:"bold")[预测信息的选择与联合表示]
  #v(3mm)
  #text(size:14pt,fill:accent)[有限读取、跨语法记忆与可兑现的编码收益]
  #v(11mm)
  #block(width:100%,inset:6mm,radius:4pt,fill:rgb("#eff6f6"))[
    #text(fill:accent,weight:"bold",size:11pt)[一位状态，三类语法]
    #v(2mm)
    #set text(size:9.5pt)
    在拟合选出的递推中，先按旧状态选择概率，再用当前真值更新。下图是一段示意路径。星号表示一次有效的状态改变。
    #v(4mm)
    #let names=("S₁","G₁","H₁","H₀","S₁","G₀","S₀","S₁","G₁","H₀")
    #let old=(0,0,0,1,1,1,1,0,0,0)
    #let new=(0,0,1,1,1,1,0,0,0,0)
    #let row(label,vals,col)=grid(columns:(25mm,)+(1fr,)*10,gutter:1mm,
      block(inset:(top:1.7mm),text(weight:"bold",label)),
      ..vals.enumerate().map(p=>{
        let v=p.at(1)
        let j=p.at(0)
        let hit=col==2 and old.at(j)!=new.at(j)
        let flag=if hit {"*"} else {""}
        let bg=if col==0 {ink} else if hit {ochre} else if v==1 {accent} else {rgb("#deedeb")}
        block(width:100%,height:8mm,radius:2pt,fill:bg,
          align(center+horizon,text(size:10pt,fill:if col!=0 and not hit and v==0 {ink} else {white},str(v)+flag)))
      }))
    #row("当前位",names,0)
    #v(1mm)
    #row("读取旧值",old,1)
    #v(1mm)
    #row("保留新值",new,2)
    #v(5mm)
    #text(fill:accent,weight:"bold")[S]  显著性为零时清零  #h(3mm) #text(fill:accent,weight:"bold")[G]  首门限只读  #h(3mm) #text(fill:accent,weight:"bold")[H]  高阶门限为一时置一
    #v(2mm)
    #text(size:8.7pt)[下标为实际的二元取值。只显示目标事件，其他语法在本例中不更新该位。]
  ]
  #v(7mm)
  #set text(size:11pt)
  本研究固定量化结果并要求原值精确恢复。几何和信息论给出资源边界，原始事件轨迹用来核对真实整数价格。图中的冻结规则未通过相对零历史校准的收益检验。
  #v(1fr)
  #line(length:100%,stroke:0.6pt+faint)
  #text(size:9pt,fill:accent)[专项理论研究稿    ·    2026 年 12 月 15 日 #h(1fr) E7-A1    /    有限预测记忆]
]
#outline(title:[分卷目录],depth:1,indent:auto)
#v(4mm)
#text(fill:accent,weight:"bold")[两条留出子流的实际节省]
#block(width:100%,height:62mm,inset:5mm,radius:4pt,fill:rgb("#f6f8fa"))[
  #set text(size:9pt)
  #let x(t)=(64+t*0.55)*1mm
  #let data=__DATA__
  #for n in (-64,0,64,128) {
    place(top+left,line(start:(x(n),1mm),end:(x(n),39mm),stroke:0.5pt+faint))
    place(top+left,dx:x(n) - 2mm,dy:40mm,text(size:8.5pt,str(n)))
  }
  #for (i,a) in data.enumerate() {
    let y=(2+i*13)*1mm
    place(top+left,dx:0mm,dy:y+2mm,text(weight:"bold",("零历史校准","先选后压","联合一位").at(i)))
    place(top+left,dx:x(0),dy:y,rect(width:a.first()*0.55mm,height:4mm,fill:accent))
    place(top+left,dx:x(a.first())+1mm,dy:y,text(size:8.6pt,fill:accent,"+"+str(a.first())))
    place(top+left,dx:x(a.last()),dy:y+4.5mm,rect(width:-a.last()*0.55mm,height:4mm,fill:ochre))
    place(top+left,dx:x(a.last()) - 6.5mm,dy:y+4.5mm,text(size:8.6pt,fill:ochre,str(a.last())))
  }
  #place(top+left,dy:47mm,[
    #text(fill:accent,weight:"bold")[■  RaceHorsesC]  #h(3mm) #text(fill:ochre,weight:"bold")[■  FourPeople]  #h(4mm) 相对 Current 的位数，正值为节省
  ])
]
#text(size:9.8pt)[两条留出记录均为既有 QP32 子流，未计入额外模型信令。联合方法相对先选后压，名义少约 2.28 位，完整区间与字节结算后多用 8 位。]
#v(3mm)
#text(fill:accent,weight:"bold")[阅读提示]
#v(1mm)
选择与表示的主定理见 C、D 和 F。独立噪声和释放决策见 H。触发次序见 I。概率菜单与整数价格见 J 至 M。原始条件、验证边界和创新性对照均单列。
#pagebreak()
