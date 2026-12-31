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
1: call("阅读顺序","第 3 至 7 节推导传递位和集合选择，第 8 至 10 节给出执行方法与实际算例。效果、风险和代价见第 11 至 20 节。"),
3: panel(("输入","已传幅值"),("共享状态","原两位与一位校验"),("输出","允许的重建集合")),
4: call("从哪里取得额外信息","标签 0 与 2 走过相同的旧后继。新增一位使它们分开，而 0 与 4 仍可合并。"),
5: panel(("八态","区分两个后续问题"),("六类","只剩最后一问"),("三类","只需给出菜单")),
6:call("算法含义","先把所有共同规则都能保证的那一部分拿出，再计算各标签单独至多能恢复多少。超过上界的目标无需继续枚举。"),
7:call("从表还原到布尔关系","只有终态 2、3 在长块上关闭。其余六项的缩放只看终态最低位，因此不需要逐系数访问菜单表。"),
8:panel(("解析侧","原幅值与异或"),("终止处","确定是否读一位"),("重建侧","确定整数倍率")),
9: call("容易混淆的两种价格","旧候选有当时的分数位和整数重建误差。扩展搜索依赖冻结的代理单价，不能挪用旧候选的价格。"),
10:call("复算位置","复算包 tables/example.csv 在每个样本中分别保存两套尺度的实际路径见证。"),
11:call("从失败中保留的条件","接收答案不宜固定成必须满足的正负号。T32 允许编码器保持当前中心，但必须为实际出现的选项付费。"),
12:call("条件上界","不同重建族的自由上界不可互换。这里用的是七套历史局部动作，下一节改用匹配搜索过的整体缩放。"),
13:bars("T32 四点的局部净节省",[("RaceHorsesC 27",.06874,"blue"),("RaceHorsesC 37",.07522,"blue"),("FourPeople 27",.21665,"teal"),("FourPeople 37",.05308,"blue")],.23),
14:call("消融含义","原四态能承担大部分选择。新增一位在若干候选中让门的开关更灵活，收益要与额外搜索相权衡。"),
15:call("两种限制相互印证","固定支撑容易压低缩放候选的机会。允许改支撑、但固定末位置的另一组检查也暴露了费用风险。"),
16:panel(("上一项","仅保留两位"),("当前项","保留完整索引"),("下一项","两位决定最后读出")),
17:call("不同数据使用边界","逐片名留出时，同一片的所有配置从参数估计中排除。但读出结构此前已经在部分样本上比较过。"),
18:call("适用条件","不读新的时域或空间信息。保留 Current 原有的预测、历史上下文和参考管理。"),
19:call("复杂度限额","这里是从原始计时反推的可消费预算以及状态数量级。未运行编解码计时，不给出已达标结论。"),
20:panel(("数学","Lean 4.36.0"),("原型","独立数值复算"),("工程","继续保留 Current"))
}