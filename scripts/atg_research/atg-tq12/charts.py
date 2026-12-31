base=r'''
#let note(head,x)=block(width:100%,inset:10pt,fill:rgb("#edf5f4"),radius:4pt)[
#text(size:11.4pt,weight:"bold",fill:teal)[#head]
#v(3pt)
#set par(justify:false,leading:0.68em)
#text(size:10.6pt)[#x]]
#let lane(a,p,l,c)=grid(columns:(42mm,1fr,25mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],block(width:100%,height:8pt,fill:rgb("#eaf0f4"))[#place(left,rect(height:8pt,width:p*100%,fill:c,stroke:none))],align(right,text(size:10.2pt,fill:c,weight:"bold")[#l]))
#let badge(a,x)=block(radius:4pt,width:100%,inset:9pt,fill:rgb("#e8f2f2"))[#align(center)[#text(size:11pt,weight:"bold",fill:teal)[#a] #linebreak() #text(size:10.8pt)[#x]]]
'''
extras={}
base+="""
#set par(spacing:1.10em)
#show heading.where(level:1): set block(below:1.00em)
#show heading.where(level:2): set block(above:1.10em,below:0.8em)
#show math.equation.where(block:true): set text(size:13pt)
"""
def call(a,b):return '\n#v(14pt)\n#note("'+a+'","'+b+'")\n'
def panel(a,b,c):
 return '\n#v(16pt)\n#grid(columns:(1fr,1fr,1fr),gutter:8pt,'+','.join('#badge("'+u+'","'+v+'")' for u,v in [a,b,c]).replace('#badge','badge')+')\n'
def bars(a,pairs,scale):
 return '\n#v(16pt)\n#text(size:11.4pt,weight:"bold",fill:teal)['+a+']\n#v(9pt)\n'+'\n#v(7pt)\n'.join(f'#lane("{n}",{x/scale:.6f},"{x:g}%",{c})'for n,x,c in pairs)+'\n'
extras={
1:call("阅读路径","第 3 至 5 节说明可利用空间，第 8 至 11 节给出状态与算法，第 13 至 16 节评估独立收益。复杂度与验证见第 17 至 20 节。"),
3:panel(("输入","已定价的量化字"),("共享","可见的状态标签"),("输出","恢复一枚正负号")),
4:call("一位回答的算例","如果第二个可辨认的选择要多付 1.6 bit，两个等可能答案的平均增量为 0.8 bit。即使能自由安排读出，也只有 0.2 bit 可省。"),
5:bars("单次回答的理想节省，上限放宽到可自由指定答案", [("只有出口低位",.1671,"blue"),("四种出口",.2075,"teal"),("联合标签",.2384,"teal"),("所有不同字",.2755,"blue")],.30),
6:call("适用范围","不同的余量可以结合传输。若要超出本节的上界，需要改变固定类别、独立分字或原表示条件中的至少一项。"),
7:call("从局部翻转到联合选择","改变符号会损失重建精度。下一步保留待恢复的真实符号，改用别处本来就有的量化自由度。"),
8:panel(("出口","2 位"),("非零数","1 位奇偶"),("末位置","1 位奇偶")),
9:panel(("等待","更新状态"),("消费","读一位并右移"),("片段结束","丢弃未用高位")),
10:call("最优性的边界","角色已经固定，接受的答案是旧符号。若要允许变更角色，动态规划还需表示调度计数以及可传的答案。"),
11:call("可核算记录","材料包的 tables/trace.csv 列出了原位置、候选标签、掩码、读出、后继和局部代价。"),
12:call("避免混入旧收益","每种候选池都有自己的无约束参考。各行的独立收益可以讨论，但不能彼此求和。"),
14:panel(("前向","路径选择"),("反向","最低价格核验"),("对角公式","逐个答案核验")),
15:bars("从原路径到可能的净节省，LB 21 窗", [("可用位置毛值",.3506,"blue"),("目标",.20,"blue"),("D12 价格移用",.1685,"teal"),("B12 价格移用",.1568,"teal")],.36),
16:call("未量化的失效情形","接收位置改变后，纠正一个符号无法恢复状态同步。必须重新检查整段，必要时关闭隐式传递。"),
17:bars("六点平均，使用原终态差价时", [("旧估价预测",.2473,"blue"),("存档实际结算",.1388,"teal"),("四终态全部复核",.1961,"teal")],.26),
18:call("搜索代价与硬件状态是两个量","同一套解码规则只需维护一个寄存器。编码器提前保留更多可能的寄存器，才能用未来要求决定现在的字。"),
19:call("工程风险","预算按最终入选的亮度块划分。若对模式搜索中的每个中间入口反复求解，实际可用时间会大幅下降。"),
20:panel(("理论","Lean 4.36.0"),("数据","旧轨迹与数值复核"),("工程","保留 Current"))
}
