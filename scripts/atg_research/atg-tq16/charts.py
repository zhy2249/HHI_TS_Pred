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
1:call("阅读路径","第 2 至 3 节核对原软件和档案。第 4 至 11 节推导几何、价格和可恢复性。第 12 至 13 节给出冻结算法。第 14 至 21 节比较效果、开销和适用条件。"),
3:panel(("401,902","历史亮度块"),("231,548","原残差完全对齐"),("197,315","参与替代比较")),
4:panel(("显式编号","已支付的语法"),("DQ 状态","幅值决定的标签"),("联合地址","唯一的矩阵对")),
5:call("训练和解码的分界","按强弱端分组只用于估计统计参数。解码时读取整数矩阵，无需知道残差或估计方差。"),
6:panel(("生成","协方差或边界图"),("量化","带概率代价的路径"),("更新","按胜者投影")),
8:call("为什么需要重新检查索引","改变一个级值可能使绝对值和从 33 降至 32，此时第 5 和第 6 个编号均不再合法。"),
9:panel(("码长节省","少发的编号位"),("路径损失","被迫选择的出口"),("净增量","必须同时核算")),
10:bars("留出帧间新基库 · 固定四个编号时的最大可恢复价值",[("每块任选基",.46460,"blue"),("共享地址后上界",.05644,"teal")],.5),
11:panel(("0.10035%","有利的新选择"),("0.03977%","被挤掉的旧选择"),("0.06057%","留出净节省")),
12:call("编号读法","例如帧间编号 3、终态 1，在完全替代方案 F 中读第 7 对图基。RP 只改这一个帧间地址，同一编号其余终态仍走原表。"),
13:call("同步原则","码流只传原口径的索引和量化值。训练样本的残差、失真、未来帧信息均不属于解码器的输入。"),
15:panel(("9 / 9","指定主值为正"),("8 / 9","局部复核为正"),("5 / 9","最终复核为正")),
16:call("价差敏感性","最终误差下即使允许事后重选，九窗仍只有 0.02302% 的节省。这个重选不能用于实际在线决策。"),
17:call("经验边界","层次更细的模型容易记住训练窗口的方向分布。应把筛选与留出分开判断，尤其注意低频系数和首帧。"),
18:panel(("1.844 位","新方向补位"),("4.166 位","旧地址损失"),("先配对","再计算净变化")),
20:panel(("13,470","穷举量化字"),("1,280","最优值核对"),("6,300","小表界核验")),
21:call("推荐顺序","保留 RP 的分配规则、完整替代的反例和有限表上界。优先解决候选筛选的可靠性，暂不投入更大规模编码。")
}
