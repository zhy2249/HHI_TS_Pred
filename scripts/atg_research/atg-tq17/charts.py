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
1:call("结论边界","以下各页区分固定字、同池重新选择、另一价格和存档误差复核。旧窗口给出的等效位数不包含后续预测和重新滤波。"),
2:panel(("22,776","Q 的亮度块"),("197,315","L 的比较块"),("28","L 的 I 帧观察")),
3:panel(("量化路径","提供可读标签"),("显式编号","只保留消歧位"),("合成矩阵","以同一条路径寻址")),
4:call("最小周期","两个相距两步的位置翻转时，旧相位能重新汇合，新增标签保留差异。方向选择所需的信息正是这个被旧相位忘掉的区别。"),
5:panel(("0、1","直接恢复"),("四选一","不再传编号位"),("六选一的 2 至 5","只需一位")),
6:call("重要区分","Cg 单独改变几何，B0 单独改变编号传递。联合版本中，每次重新选择都检查同一条路径能否同时履行两个任务。"),
7:panel(("两位","激活时省下的费用"),("减去","放弃最低价字的损失"),("还有多少","取决于可达的次优路径")),
8:call("不可直接移用的情形","两段改变即使分别保持 DQ 终态，也可能分别和共同越过不同的编号门限。此时应先保留门限信息，再做合并。"),
9:panel(("4 态","只保留原赢家"),("4 态加备用边","一次前驱替换"),("16 态","联合保留标签和相位")),
11:bars("留出九窗 · 可恢复共同表与放宽的差距",[("D0 固定规则",.20337,"teal"),("事后最优共同表",.21362,"blue"),("逐块免费设置",.49842,'rgb("#b36536")')],.55),
12:call("如何解释交互量","联合表示成立只要求同一条路径可合法恢复。若要主张两者额外相互增强，还需要在独立样本中观察到稳定的正交互。"),
14:panel(("9 / 9","主估计为正"),("5 / 9","主估计超过 0.20%"),("3 / 9","最终复核超过 0.20%")),
15:bars("留出样本 · 用各自帧型的真实旧码量归一",[("全部窗口",.20337,"blue"),("I 帧",.2572,"teal"),("B 帧",.15797,"blue")],.3),
16:call("限制在哪里","该对照不允许为了改变变换基而生成其他投影路径。对那些缺少完整系数的候选，只能给出乐观和保守解释。"),
17:panel(("0.15863%","留出主估计下界"),("0.20337%","指定情形"),("0.24643%","留出主估计上界")),
20:call("解码顺序","幅值恢复 → 形成 K、U、s、h → 读出核心地址 → 必要时补一位 → 选择矩阵与恢复符号。"),
21:panel(("57","Lean 命题"),("111,036","穷举量化字"),("44","空缓存复算表")),
22:call("当前建议","将 D0 保留为研究原型，B0 用于隔离传递贡献。对整机性能和标准化收益的判断留待后续真实验证。")
}
