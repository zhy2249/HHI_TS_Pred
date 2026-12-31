#let axisink=rgb("#597588")
#let rule=rgb("#c8d8de")
#let graphic(body)=block(width:100%,height:45mm,fill:rgb("#f6f9fa"),inset:4mm,radius:3pt,breakable:false,body)
#v(4mm)
#text(fill:accent,weight:"bold")[图 1　两层任务如何恰好互补]
#graphic({
  set text(size:8.6pt)
  let x(t)=(10+83*t)*1mm
  let y(v)=(31-26*(v - 1))*1mm
  for p in (1,1.5,2) {
    place(top+left,line(start:(x(0),y(p)),end:(x(1),y(p)),stroke:0.45pt+rule))
    place(top+left,dx:1mm,dy:y(p) - 1.5mm,text(fill:axisink,str(p)))
  }
  for p in (0,0.5,1) {
    place(top+left,line(start:(x(p),y(1)),end:(x(p),y(2)),stroke:0.45pt+rule))
    place(top+left,dx:x(p) - 1mm,dy:32mm,text(fill:axisink,str(p)))
  }
  place(top+left,line(start:(x(0),y(1)),end:(x(1),y(2)),stroke:(paint:axisink,thickness:0.8pt,dash:"dashed")))
  for (i,j,k,h,c) in ((0,1,0.5,2,ochre),(0.5,2,1,2,ochre),(0,1,0.5,1,accent),(0.5,1,1,2,accent)) {
    place(top+left,line(start:(x(i),y(j)),end:(x(k),y(h)),stroke:1.6pt+c))
  }
  place(top+left,dx:102mm,dy:3mm,block(width:58mm)[
    #text(fill:ochre,weight:"bold")[上折线]  最难任务的谱 \
    #text(fill:axisink)[虚　线]  单层下界的加权和 \
    #text(fill:accent,weight:"bold")[下折线]  最有利的辅助任务
    #v(1mm)
    横轴为细层权重，纵轴为位数。每处折线到虚线的距离相等。独立任务联合后，两项偏差恰好抵消。详见 F2。
  ])
})
#v(3mm)
#text(fill:accent,weight:"bold")[图 2　同分布的两个加权自信息仍产生对数级差距]
#graphic({
  set text(size:8.6pt)
  let x(t)=(10+83*t/16)*1mm
  let y(v)=(31-8.8*v)*1mm
  for p in (0,1,2,3) {
    place(top+left,line(start:(x(0),y(p)),end:(x(16),y(p)),stroke:0.45pt+rule))
    place(top+left,dx:1mm,dy:y(p) - 1.5mm,text(fill:axisink,str(p)))
  }
  for p in (0,4,8,12,16) {
    place(top+left,dx:x(p) - 1mm,dy:32mm,text(fill:axisink,str(p)))
  }
  let a=__DATA__
  place(top+left,line(start:(x(4.3510053),y(0)),end:(x(16),y(2.912249)),stroke:(paint:ochre,thickness:1pt,dash:"dashed")))
  for (i,p) in a.enumerate() {
    if i > 0 {
      let prev=a.at(i - 1)
      place(top+left,line(start:(x(prev.first()),y(prev.last())),end:(x(p.first()),y(p.last())),stroke:0.65pt+accent))
    }
    place(top+left,dx:x(p.first()) - 0.85mm,dy:y(p.last()) - 0.85mm,circle(radius:0.85mm,fill:accent))
  }
  place(top+left,dx:102mm,dy:3mm,block(width:58mm)[
    #text(fill:accent,weight:"bold")[实　点]  组合和计算的差值 \
    #text(fill:ochre,weight:"bold")[虚　线]  大块长下的渐近式
    #v(1mm)
    横轴为块长的二进制对数，纵轴为乙减甲的整块谱位数。块长扩大 16 倍，渐近差距增加 1 位。详见 I.4 及复核卷。
  ])
})
