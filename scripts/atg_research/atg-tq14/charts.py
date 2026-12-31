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
1:call("阅读顺序","第 3 至 6 节推导同出口与局部求解条件。第 7、8 节核算旧池。第 9 至 15 节验证联合支撑新表示。其余章节讨论反例和标准化风险。"),
2:panel(("Q","旧路径价格"),("W","尺度对照"),("L","长窗投影")),
3:panel(("第 1、3 项","保留同一列奇偶"),("第 2、4 项","保留另一列奇偶"),("共同后缀","DQ 相位一致")),
4:call("一步的含义","两个单位必须一起提交。若只做完一次奇偶翻转便进入下一段，出口可能改变。"),
5:panel(("固定出入口","四种模式"),("固定模式","两个成对问题"),("比较组合","保留最低价与见证")),
6:call("两个不同的问题","是否能恢复同一状态由代数决定。是否能保持费用还取决于真实的语法、符号、邻域与失真响应。"),
7:call("对照边界","这些数字描述旧候选仍有的择优机会。其中不限终态的行超出本轮关键约束，不能用于声明达标。"),
8:bars("同组同出口赢家的互斥贡献，百分点",[("新增且删除",.02750,"teal"),("只增加",.02225,"blue"),("只删除",.01583,"blue"),("支撑不变",.00258,"blue")],.030),
9:call("读取顺序","实际符号预测沿用原中心。最终重建才读取成对参数，避免要求解码器在未知符号时先做方向选择。"),
10:call("由数据确定的区别","共用表示能否泛化，取决于不同观察是否支持同一个移动方向。不能只用单一投影下最有利的位移。"),
11:panel(("编码端","保留出口约束"),("码流侧","原幅值与符号"),("解码端","成对确定中心")),
12:call("明细","tables/illustration.csv 保存这些位置的输入系数、步长、权重、状态、重建和逐项价格。"),
13:call("解读","四位置的重选仅占 P4-J 六点总值的约 1.3%。不能把调整原赢家的价值都算给改变支撑。"),
14:call("独立性","两个追加点只用于追加复核。片名互换测试关闭同名参数贡献，但既有模板和结构选择仍有先前使用历史。"),
15:call("局部代价与闭环之间","误差投影没有重新计算预测信号、实际滤波响应或自适应上下文。它的作用是检验收益方向是否经得起改变计价口径。"),
16:call("反例的意义","八个方向都可恢复，表示也可逆。但如果重建和价格的原配对更适合源分布，完全可逆的置换也可能增加码量。"),
17:call("恢复所需的信息","接收端必须知道哪一对、如何改变以及是否需要改变。省许多原始位的路径也可能需要很长的地址。"),
18:call("适用条件","价格界不覆盖任意新支撑、新信号和新概率模型。它用于排除在给定候选域和中心半径内没有足够价值的修改。"),
19:call("实现边界","比较次数、状态存储和整机 CPU 时间分别评价。旧计时只能给出可花费的额度。"),
20:panel(("理论","有限形式证明"),("数据","候选与投影核对"),("工程","保留 Current"))
}