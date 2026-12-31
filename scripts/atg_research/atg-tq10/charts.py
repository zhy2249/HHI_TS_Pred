base=r'''
#let note(head,x)=block(width:100%,inset:10pt,fill:rgb("#edf5f4"),radius:4pt)[
#text(size:11.4pt,weight:"bold",fill:teal)[#head]
#v(3pt)
#set par(justify:false,leading:0.68em)
#text(size:10.6pt)[#x]]
#let lane(a,p,l,c)=grid(columns:(42mm,1fr,25mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],block(width:100%,height:8pt,fill:rgb("#eaf0f4"))[#place(left,rect(height:8pt,width:p*100%,fill:c,stroke:none))],align(right,text(size:10.2pt,fill:c,weight:"bold")[#l]))
#let badge(a,x)=block(radius:4pt,width:100%,inset:9pt,fill:rgb("#e8f2f2"))[#align(center)[#text(size:11pt,weight:"bold",fill:teal)[#a] #linebreak() #text(size:10.8pt)[#x]]]
'''
extras={
1:r'''
#v(12pt)
#note("阅读建议","第 3 至 6 节推导选择与基变换。第 9 至 12 节介绍联合补偿、共同规则和算例。第 15 至 16 节说明共享表的上界，第 18 至 19 节讨论计算预算。")
''',
3:r'''
#v(14pt)
#grid(columns:(1fr,12pt,1fr,12pt,1fr),align:horizon,badge("合法字","允许怎样改"),[→],badge("近价字","改动要付多少"),[→],badge("可恢复动作","能区分什么"))
''',
5:r'''
#v(11pt)
#note("手算例","两段翻转分别需 0.82 与 0.07 bit，两种改动都保持兼容出口时，只需后者即可承担共同的奇偶变化。若第二段的入口会随第一段改变，必须回到联合最小化。")
''',
8:r'''
#v(15pt)
#grid(columns:(1fr,12pt,1fr,12pt,1fr),align:horizon,badge("16 个坐标","首个 4 × 4 区域"),[→],badge("120 个平面","所有不同坐标对"),[→],badge("1441 套基","每面 12 角加原基"))
''',
9:r'''
#v(13pt)
#lane("固定位置，短段",0.5523,"11.05%",blue)
#v(7pt)
#lane("固定位置，延长后",0.7699,"15.40%",teal)
#v(7pt)
#lane("固定支撑，短段",0.0687,"1.37%",blue)
#v(7pt)
#lane("固定支撑，延长后",0.0829,"1.66%",teal)
#v(5pt)
#text(size:9.4pt)[两种标签差价在 1 bit 内的比例。横轴上限为 20%。]
''',
11:r'''
#v(13pt)
#note("恢复接口","状态 1 选择两列旋转，其余三态保留原列。状态由原幅值确定，因此旧图到状态 1 的路径不能免费保留旧语义。")
''',
14:r'''
#v(11pt)
#lane("有利块贡献",0.9241,"+0.05545%",teal)
#v(6pt)
#lane("损失块幅度",0.8439,"−0.05063%",rgb("#ad542a"))
#v(6pt)
#lane("相抵后",0.0802,"+0.00481%",blue)
#v(3pt)
#text(size:9.4pt)[条长表示绝对量，标尺上限为 0.06%。]
''',
15:r'''
#v(10pt)
#note("设计含义","如果连放宽后的上界仍低于目标，继续微调同一表内的角度就无力跨过该界。应检查端点之外还能读取什么，以及允许改变的支撑范围。")
''',
17:r'''
#v(14pt)
#note("投影限制","滤波后误差是旧信号在另一度量中的读数。没有重新运行滤波器，也没有观测新表示改变后续预测或滤波参数的影响。")
''',
20:r'''
#v(12pt)
#note("独立复算","证明包只依赖 Lean 4.36.0 的 Std。完整材料中的 reproduce.sh 可复算冻结点和全部开发表，无需 HHI 可执行文件、原始视频及码流。")
'''}
# Basis samples for a square 8 x 8 orthogonal cosine model. Differences share one diverging scale.
import math
def tile(title,f,k):
 a=2*math.atan(k/64)
 c,s=math.cos(a),math.sin(a)
 cells=[]
 for y in range(8):
  for x in range(8):
   b=math.sqrt(2)*math.cos(math.pi/8*f[0]*(y+.5))*math.cos(math.pi/8*f[1]*(x+.5))
   d=(c-1+s*b)/.095
   t=min(1,abs(d))
   v=(7,106,100)if d>0 else (183,76,28)
   color=''.join('%02x'%round(245*(1-t)+z*t)for z in v)
   cells.append('rect(width:11pt,height:11pt,stroke:none,fill:rgb("#'+color+'"))')
 return 'align(center,block([#grid(columns:8,gutter:0.4pt,'+','.join(cells)+')#v(3pt)#text(size:9.4pt)['+title+']]))'
extras[6]='\n#v(11pt)\n#text(size:11.1pt,weight:"bold",fill:teal)[示意　X2 重构第一根基向量后，相对原 DC 列的增量]\n#v(4pt)\n#grid(columns:(1fr,1fr,1fr),gutter:6pt,'+','.join([tile('原基',(1,0),0),tile('帧内 0 与 1',(1,0),-2),tile('帧间 0 与 5',(0,2),-2)])+')\n#v(4pt)\n#text(size:9.3pt)[8 × 8 正交余弦示例。绿色表示增大，棕色表示减小。颜色尺度相同。]\n'
extras[18]=r'''
#v(12pt)
#note("一个边界例子","两个入口有相同的预测类型。复核净值分别是 0.3 和 −0.2 bit，各占一半。只看类型会全部复核，平均净值 0.05 bit。若出口差价恰能区分两者，只复核第一类，平均净值 0.15 bit，新增决策价值为 0.10 bit。")
'''
extras[16]=r'''
#v(13pt)
#lane("初始共享表上界",0.80564,"0.02015%",blue)
#v(7pt)
#lane("逐块价格优化后",0.43846,"0.01097%",teal)
#v(7pt)
#lane("事后已找到的表",0.37048,"0.00926%",teal)
#v(4pt)
#text(size:9.4pt)[八个 LB 留出点，横轴上限为 0.025%。上界数值向上保留，条长取计算值。]
'''
