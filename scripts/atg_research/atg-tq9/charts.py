base=r'''
#let note(head,x)=block(width:100%,inset:10pt,fill:rgb("#edf5f4"),radius:4pt)[
#text(size:11.4pt,weight:"bold",fill:teal)[#head]
#v(3pt)
#set par(justify:false,leading:0.68em)
#text(size:10.6pt)[#x]]
#let lane(a,p,l,c)=grid(columns:(42mm,1fr,25mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],block(width:100%,height:8pt,fill:rgb("#eaf0f4"))[#place(left,rect(height:8pt,width:p*100%,fill:c,stroke:none))],align(right,text(size:10.2pt,fill:c,weight:"bold")[#l]))
#let badge(a,x)=block(radius:4pt,width:100%,inset:9pt,fill:rgb("#e8f2f2"))[#align(center)[#text(size:11pt,weight:"bold",fill:teal)[#a] #linebreak() #text(size:10.8pt)[#x]]]
'''
extras={1:r'''
#v(12pt)
#note("报告的三条阅读线索","第 3 至 9 节推导数学机制。第 10 至 14 节核查代理量失效的位置。第 15 至 18 节分析旧路径选择的余量和调用预算。第 19 节提供手算例和证明索引。")
''',3:r'''
#v(14pt)
#grid(columns:(1fr,12pt,1fr,12pt,1fr),align:horizon,badge("未来任务","要回答什么"),[→],badge("状态划分","还能忘掉什么"),[→],badge("候选与代价","付费后能省多少"))
''',4:r'''
#v(13pt)
#grid(columns:(1fr,1fr),gutter:8pt,badge("偶数边与零边","0 → 0　1 → 2　2 → 1　3 → 3"),badge("奇数边","0 → 1　1 → 3　2 → 0　3 → 2"))
''',5:r'''
#v(11pt)
#grid(columns:(1fr,12pt,1fr,12pt,1fr),align:horizon,badge("36 张表","可跳过全零组"),[→],badge("24 张表","可达且四类可辨"),[→],badge("12 类","消去相位重命名"))
''',6:r'''
#v(14pt)
#grid(columns:(1fr,12pt,1fr,12pt,1fr),align:horizon,badge("内部位置","0　1　2　3"),[→],badge("最后一位","{0, 2}　{1}　{3}"),[→],badge("完成","不再读相位"))
#v(9pt)
#note("另一种用法","G2 保留两个偶类标签，允许按倒数第二个幅值的奇偶交换去向。若两个标签读取同一重建表，这个交换不会改善模型内的最优值。")
''',7:r'''
#v(14pt)
#note("可手算的边界","若归一输入为 1.60，旧窗口有四个正索引，新规则只产生两个。若输入为 3.30，旧索引为 1 至 4，新窗口为 2 至 5，替换掉的两个正索引处于同一模 4 类。")
''',10:r'''
#v(9pt)
#lane("同输入部分",0.02821,"0.00869",teal)
#v(6pt)
#lane("有差异部分",0.97179,"0.29927",rgb("#a65428"))
#v(4pt)
#text(size:9.5pt)[两行均使用六窗完整分母，条长按总代理收益归一。]
''',11:r'''
#v(10pt)
#lane("旧代理字换中心",0.7483,"0.03742%",teal)
#v(5pt)
#lane("按新规则重选",0.1001,"0.00500%",blue)
#v(4pt)
#text(size:9.6pt)[LB 八个留出点，标尺上限为 0.05%。]
''',12:r'''
#v(8pt)
#note("分母没有变化","LB 八窗的普通变换分析覆盖 49192 个 TU，旧误差投影覆盖 176618 个。二者都用同一批参考窗口作分母，不能将结果相减后归因给一种变换。")
''',15:r'''
#v(11pt)
#lane("仅终态",0.43616,"0.10904%",blue)
#v(6pt)
#lane("固定末位置",0.69912,"0.17478%",blue)
#v(6pt)
#lane("完整候选池",0.94968,"0.23742%",teal)
#v(4pt)
#text(size:9.6pt)[各行独立相对原字，标尺上限为 0.25%，不能相加。]
''',20:r'''
#v(15pt)
#note("复算入口","完整归档中的 replicate.sh 可离线复算。只核对数学结论时，使用证明包中的 lab/check.sh 即可。两种方式均不需要原始视频或 HHI 可执行文件。")
'''}
