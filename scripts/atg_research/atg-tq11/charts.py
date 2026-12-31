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
#note("阅读顺序","第 3 至 8 节解释可恢复条件和联合表示。第 13 至 17 节区分模型贡献、访问顺序与跨片名效果。第 18 至 20 节说明资源与证明边界。")
''',
3:r'''
#v(12pt)
#grid(columns:(1fr,10pt,1fr,10pt,1fr),align:horizon,badge("支撑集合","哪些位置非零"),[→],badge("幅值子集","哪些超过一"),[→],badge("剩余层","余量和符号"))
''',
4:r'''
#v(14pt)
#note("四位置算例","从四个位置中选两个非零，其中一个达到二级。支撑有六种，二级位置有两种，共十二种联合字。即使数目相同，主对角线附近和远端的两种图案也可能具有不同的编码价格。")
''',
5:r'''
#v(13pt)
#grid(columns:(1fr,10pt,1fr,10pt,1fr),align:horizon,badge("层 0","横 1　纵 1"),[→],badge("层 1","横 0　纵 1"),[→],badge("层 2","只读纵 1"))
''',
8:r'''
#v(10pt)
#note("反例","为两个等概率选择各报 0.75 的质量，直接相加会表现为小于 1 bit。两者合计超过 1，无法构成合法区间。对两个价格一起归一后仍要付 1 bit。")
''',
12:r'''
#v(11pt)
#grid(columns:(1fr,10pt,1fr,10pt,1fr),align:horizon,badge("原幅值","1　和　3"),[→],badge("联合头部","1 × 3 + 2 = 5"),[→],badge("另补高层","继续　停止"))
''',
14:r'''
#v(11pt)
#lane("末位置 A",0.12538/0.15,"0.12538",teal)
#v(5pt)
#lane("支撑 S",0.03886/0.15,"0.03886",blue)
#v(5pt)
#lane("首幅值 M",0.06185/0.15,"0.06185",blue)
#v(5pt)
#lane("延续 G",0.02914/0.15,"0.02914",blue)
#v(3pt)
#text(size:9.3pt)[主组的名义贡献，单位为百分点，单行标尺上限为 0.15。]
''',
18:r'''
#v(10pt)
#lane("原二元回答",1,"1684 万",blue)
#v(6pt)
#lane("联合逻辑符号",0.475166,"800 万",teal)
''',
19:r'''
#v(13pt)
#lane("R4 平均",0.37336/2.5,"0.373%",teal)
#v(5pt)
#lane("R4 最重单点",1.7701/2.5,"1.770%",blue)
#v(5pt)
#lane("R6 最重单点",2.40225/2.5,"2.402%",rgb("#ad542a"))
#v(4pt)
#text(size:9.4pt)[仅为纯查表函数的时间折算，单行上限 2.5%。]
''',
20:r'''
#v(11pt)
#note("独立复核","证明包可单独检查。完整材料包含匿名化的数值记录、冻结模型、阈值清单、统计程序、训练程序及复算说明，不依赖原视频或编解码可执行文件。")
'''.replace('匿名化的数值记录','按测试点整理的数值记录')}
