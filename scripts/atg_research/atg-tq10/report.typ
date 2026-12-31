
#set document(title:"TQ10 · 可恢复表示与低频变换基", author:"视频编码数学研究")
#let navy=rgb("#142f47")
#let teal=rgb("#006959")
#let light=rgb("#cfdee1")
#let blue=rgb("#245377")
#set text(font:("Noto Sans CJK SC","Libertinus Serif"),size:13.2pt,lang:"zh",region:"CN",fill:navy)
#set par(leading:0.96em,justify:true)
#set page(paper:"a4",margin:(left:18mm,right:18mm,top:20mm,bottom:19mm),
header:context [#set text(size:8.4pt,fill:teal)
信息表示与视频编码    /    可恢复表示与低频变换基 #h(1fr) TQ10    ·    2026.12.22
#v(-5pt)#line(length:100%,stroke:0.55pt+light)],
footer:context [#set text(size:8.3pt,fill:teal)
数学分析    /    低频变换基与联合补偿    /    理论与历史轨迹分析 #h(1fr) #counter(page).display("1")])
#show heading: set text(fill:teal)
#show heading.where(level:1): set text(size:19pt,fill:navy)
#show heading.where(level:2): set text(size:14.5pt)
#show link: set text(fill:rgb("#155581"))
#show math.equation.where(block:true): set text(size:11pt)
#show math.equation.where(block:true): set block(above:0.83em,below:0.83em)
#set table(stroke:0.36pt+light,inset:5.4pt,fill:(_,j)=>if j==0 {rgb("#d5eeeb")} else if calc.rem(j,2)==0 {rgb("#f3f7fa")} else {white})
#show table: set text(size:10.8pt)
#show table: set par(justify:false,leading:0.5em)
#show raw: set text(font:("DejaVu Sans Mono","Noto Sans CJK SC"),size:8.35pt)








#page(header:none,footer:none)[
#v(7pt)
#text(size:11pt,weight:"bold",fill:teal)[TQ10    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(23pt)
#text(size:24pt,weight:"bold")[可恢复表示自由度]
#v(4pt)
#text(size:23pt,weight:"bold")[与低频变换基设计]
#v(9pt)
#text(size:12.4pt,fill:teal)[当量化字承担变换选择时，能保留多少有价值的第二选择？]
#v(18pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13.2pt,weight:"bold")[保留 Current，暂不推荐接入 X2]
#v(6pt)
#text(size:11pt)[单看备选数量，会忽略原先最便宜的表示也可能变贵。将两种代价一起约束后，主候选仅有微弱局部改善，按滤波后误差复核时方向反转。]]
#v(20pt)
#text(size:12pt,weight:"bold")[八个 LB 留出点　/　局部等效节省]
#v(5pt)
#text(size:9.7pt)[正值代表改善。相同有限价格模型下，按完整参考窗口码量归一。]
#v(10pt)
#let metric(name,y,c)=grid(columns:(48mm,1fr,26mm),gutter:5pt,align:horizon,
text(size:10pt)[#name],block(width:100%,height:12pt,fill:rgb("#f3f7fa"))[
#place(left+horizon,dx:18%,line(angle:90deg,length:16pt,stroke:0.65pt+navy))
#place(left+horizon,dx:if y < 0 {(18+y*820)*1%} else {18%},rect(fill:c,width:calc.abs(y)*820%,height:9pt,stroke:none))],align(right,text(size:10.6pt,weight:"bold",fill:c)[#y%]))
#metric("免费逐块选择两套基",0.09478,blue)
#v(10pt)
#metric("四出口共享表上界",0.01097,teal)
#v(10pt)
#metric("冻结候选 X2",0.00481,teal)
#v(10pt)
#metric("原路径选择后换滤波投影",-0.01640,rgb("#ad542a"))
#v(13pt)
#text(size:10pt)[第一行假定逐块选择无须传递。第二行限定每个出口只使用一套跨块共享的旋转。最后一行固定 X2 的选择，换用旧滤波后误差估算。]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[62 条 Lean 命题　·　401902 个历史亮度块　·　两套独立价格计算]
#v(3pt)
#text(size:9.5pt)[数学推导及旧数据复算。没有新编解码、BD-rate 或耗时测量。]
]

#let note(head,x)=block(width:100%,inset:10pt,fill:rgb("#edf5f4"),radius:4pt)[
#text(size:11.4pt,weight:"bold",fill:teal)[#head]
#v(3pt)
#set par(justify:false,leading:0.68em)
#text(size:10.6pt)[#x]]
#let lane(a,p,l,c)=grid(columns:(42mm,1fr,25mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],block(width:100%,height:8pt,fill:rgb("#eaf0f4"))[#place(left,rect(height:8pt,width:p*100%,fill:c,stroke:none))],align(right,text(size:10.2pt,fill:c,weight:"bold")[#l]))
#let badge(a,x)=block(radius:4pt,width:100%,inset:9pt,fill:rgb("#e8f2f2"))[#align(center)[#text(size:11pt,weight:"bold",fill:teal)[#a] #linebreak() #text(size:10.8pt)[#x]]]

#pagebreak(weak:true)
= 1　用同一套恢复规则衡量选择
本轮从可恢复表示自由度出发设计变换基，并把信息补偿与决策价值放在同一张量化图上计价。#strong[在现有样本和本轮候选族中，证据不足以支持额外复杂度不超过 2% 时获得 0.20% 的编码收益。] 建议继续保留重训练 Current。

下表为 LB 八个留出点的局部等效节省。正数代表节省，分母为完整参考窗口比特。受限的数学模型允许重选幅值，保持原预测、主变换家族、末位置和窗口不变。

#figure(
  align(center)[#table(
    columns: 2,
    align: (auto,right,),
    table.header([问题], [结果],),
    table.hline(),
    [免费逐块任选原基和 X2 的旋转基], [+0.09478%],
    [使用共同约定的出口规则 X2], [+0.00481%],
    [采用 Q12 定点矩阵，按相同选择重算], [+0.00480%],
    [相同 Q12 改动按原滤波后误差投影复核], [−0.01640%],
    [四个出口各自任选一套共享基的事后上界], [+0.01097% 以内],
  )]
  , kind: table
  )

第一行允许编码器逐块指定动作，也不要求解码器能恢复这个选择。最后一行要求所有块遵守同一张表，故二者没有矛盾。上界只约束第 15 至 16 节的有限家族。

== 1.1 取得的具体成果
构造基于出口状态的两基选择规则，推导一次路径汇合后仍能恢复的标签，定量比较共同承担选择信息和显式传递的代价。提出能逐个变换块核验的共享表上界。完成 Lean 定理、两套独立数值计算及小型穷举。

本轮没有编码、解码、码流重放、重建画面生成或计时。所有数值均不代表实际 BD-rate。没有把 TQ9 旧格点路径复核的收益加进来。

#v(12pt)
#note("阅读建议","第 3 至 6 节推导选择与基变换。第 9 至 12 节介绍联合补偿、共同规则和算例。第 15 至 16 节说明共享表的上界，第 18 至 19 节讨论计算预算。")

#pagebreak(weak:true)
= 2　历史数据能回答什么
重训练 Current 源码树为 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`。读取 TQ7 留存的 TU、非零投影和局部误差记录，与 TQ9 数字档案及指纹对照。亮度 10 位，四状态 DQ，边长 4 至 32，非空、非 IBC，排除变换跳过、显式缩放和符号隐藏，允许延迟符号处理。

#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,right,auto,),
    table.header([分组], [点数], [片名与用途],),
    table.hline(),
    [拟合], [12], [BQMall、Johnny、PartyScene],
    [开发], [5], [BasketballDrill、KristenAndSara],
    [留出 LB], [8], [FourPeople 从 96、RaceHorsesC 从 32 开始，各四个 QP],
    [留出 RA], [1], [RaceHorsesC 从 128 开始，QP32],
  )]
  , kind: table
  )

共 LB\_HIGH 21 个 32 帧点、RA\_HIGH 5 个 33 帧点。QP 为 22、27、32、37 的子集。837 帧包含不同 QP 对同一画面的重复使用。各片此前均曾用于研究。冻结后才计算本轮留出得分。用留出数据求事后最优值另行登记，不用于选定 X2。

== 2.1 两种覆盖
共 401902 个不重复计费的历史块观测，4723143 个非零投影位置。普通 DCT-II、无 SBT 及非分离变换的子集为 118485 块，适合评估固定低频基和重新选择非零位置。宽覆盖分析仅使用原有非零坐标，并要求至少四个非零，实际为 286629 块。二者重叠，不相加。

只在分析低维旋转平面时进一步限制位置。短窗 Q 的外部重算输入与真实量化搜索不总一致，本轮没有用它训练或验收。L 的测量同样缺失全部未选入口，不能据此断定完整模式竞争结果。

#pagebreak(weak:true)
= 3　可恢复自由度的定义
在量化入口 $i$，记 $q$ 为候选字，$B$ 为双方知道的条件，$h_B \( q \)$ 为解码可读标签，$T$ 为合成基。把失真换成比特后，对每个标签分别取最低费用 $ C_(i h) \( T \) = min_(q : h_B \( q \) = h) { D_i \( T \, q \) \/ lambda_i + R_i \( q \) } . $ 没有合法字记无穷。定义 $r_i = min_h C_(i h) \( T_0 \)$。若以原基最佳费用为预算原点，可恢复选择数为 $ M_(epsilon.alt \, i) \( T \) = \# { h : C_(i h) \( T \) lt.eq r_i + epsilon.alt } . $ 同一标签下的多个字只能回答同一个恢复任务。使用全部奇偶向量作标签时，得到的是最多可以区分的路径，仍需指定共同解码规则。

== 3.1 先处理一个反例
假设旧基的两类价为 0 和 4，新基为 100 和 101。两类价差由 4 降到 1，但原预算为 2 时，一个选择也没留下。因此同时量取第二名价格相对旧基的绝对余量，以及相对当前赢家的余量。

令 $C_(\( 2 \))$ 是第二个不同标签的价格。连续分数为 $ F_tau = integral_0^tau upright(bold(1)) { M_epsilon.alt gt.eq 2 } thin d epsilon.alt = tau - min \( tau \, \[ C_(\( 2 \)) - r_i \]_(+) \) . $ 其单位是比特区间的长度。本报告取 $tau = 1$ bit。对同一帧的这些量求和后可以和参考比特比较量级，但#strong[不能直接作为节码量]。

== 3.2 理论如何改变算法
E5 要求共同可恢复，E6 和 TQ1 决定哪些前缀能够合并，E7 和 SIR 要求留下能改变动作的区别。这里把选择的标签、可用时刻和占用价格都放入目标。没有使用原始算术张量几何的渐近结果估算 BD-rate。

#v(14pt)
#grid(columns:(1fr,12pt,1fr,12pt,1fr),align:horizon,badge("合法字","允许怎样改"),[→],badge("近价字","改动要付多少"),[→],badge("可恢复动作","能区分什么"))

#pagebreak(weak:true)
= 4　自由度怎样转化为决策价值
设两个可恢复标签的最低价为 $a \, b$。有另一项任务等概率要求标签 0 或 1。没有给出所需标签就要承担 $m gt.eq 0$ 的附加代价。若不能根据需求改选，最佳固定方案期望费用为 $min \( a \, b \) + m \/ 2$。允许按需求选字时，期望费用为 $ frac(min \( a \, b + m \) + min \( a + m \, b \), 2) . $ 二者相减得到 $ V_m \( a \, b \) = 1 / 2 \[ m - \| b - a \| \]_(+) . $ 证明只需令 $a lt.eq b$，分别讨论 $m lt.eq b - a$ 及 $m > b - a$，另一个顺序对称。Lean 对带符号整数价格给出无分母的等价恒等式。

== 4.1 一个有代价的设计准则
用撇号表示新基。若另一个任务恰好满足上述条件，整体期望节省为 $ min \( a \, b \) - min \( a' \, b' \) + V_m \( a' \, b' \) - V_m \( a \, b \) . $ 首项记录原任务付出的代价，后两项算新增可利用的选择。即使价差缩小到零，额外价值也最多为 $m \/ 2$。若旧赢家损失超过这个限度，改造无利可图。

== 4.2 真实的需求并不等概率
本轮另一项任务是改善另一组系数的表示。设标签 1 能在下游省 $g$，其真实可得值必须和达到该标签的最低代价共同比较。若目标组还依赖载体出口 $s$，应求 $ min_(s \, h) { A \( s \, h \) + B \( s \, T_h \) } . $ 不能分别取两个最小值再相加。第 9、10 节用这项约束核验跨系数选择，用 $V_1$ 作量纲明确的诊断，没有把假设任务的收益加到实际代理结果中。

#pagebreak(weak:true)
= 5　恢复协议与联合补偿
按扫描位置从 $L$ 到 0 处理，$p_i = \| q_i \| med mod med 2$。Current 的四状态写为 $s = a + 2 b$，一步为 $ T_p \( a \, b \) = \( b xor p \, a \) . $ 令 $H \( a \, b \) = a xor b$。直接代入可得 $H \( T_p s \) = H \( s \) xor p$。因此整段的奇偶和能从两端状态恢复。连续两个零恢复原状态，完整零组可跳过。

连续两步 $p \, r$ 把入口变为 $\( a xor r \, b xor p \)$。已知入口时，四种奇偶对对应四个不同出口。连续三步的两个外侧奇偶同时翻转，出口不变。此时权重 0011 循环的部分奇偶和却会翻转。它与终态是不同的读出任务。

== 5.1 多个位置共同承担一个选择
两段分别具有偶、奇最低费用 $\( a \, b \)$ 和 $\( c \, d \)$，且已知兼容的中间状态。连接两段的最小费用为 $ E = min \( a + c \, b + d \) \, #h(2em) O = min \( a + d \, b + c \) . $ 此运算有结合律。若两段偶类都不贵于奇类，$O - E = min \( b - a \, d - c \)$。于是一次翻转可由较便宜的一段承担。若中间状态也要选，必须先对每个兼容状态做上述合并，再在中间状态间取最小值。

== 5.2 什么时候可以省去一维
只用完整奇偶和时，已知入口的四态已经决定该标签。其它掩码、幅值高位或稀有模式通常不能从同一出口恢复。离线程序按四态与二元标签的乘积保留价格，最多八路。不能把这部分代价归为零。

#v(11pt)
#note("手算例","两段翻转分别需 0.82 与 0.07 bit，两种改动都保持兼容出口时，只需后者即可承担共同的奇偶变化。若第二段的入口会随第一段改变，必须回到联合最小化。")

#pagebreak(weak:true)
= 6　重新构造低频变换基
在原主变换坐标中挑两个位置 $u \, v$。原合成基的这两列为 $b_u \, b_v$。给定整数 $k$，构造 $ c = frac(4096 - k^2, 4096 + k^2) \, #h(2em) s = frac(128 k, 4096 + k^2) \, #h(2em) R_k = mat(delim: "(", c, - s; s, c) . $ 新合成列为 $c b_u + s b_v$ 和 $- s b_u + c b_v$。其余列不变。由 $\( 64^2 - k^2 \)^2 + \( 128 k \)^2 = \( 64^2 + k^2 \)^2$，得 $R_k^T R_k = I$。在欧氏模型下 $ parallel x - R_k z parallel^2 = parallel R_k^T x - z parallel^2 . $ 故只需把两个分析坐标换成 $c x_u + s x_v$ 与 $- s x_u + c x_v$，就可以在原四状态图上重新优化。即使 $v > L$ 时该处语法级固定为零，另一列的合成仍可以利用该方向。必须保留被旋入的能量，不能只在剩余非零坐标计算损失。

== 6.1 有限库与低成本约束
低频 4×4 含 16 个坐标、120 个无序平面。每平面使用 $k = plus.minus 1 \, plus.minus 2 \, plus.minus 4 \, plus.minus 8 \, plus.minus 16 \, plus.minus 32$。含原基在内共 1441 套。整数网格覆盖小到约 1.79°、大到约 53.13° 的旋转。所有上界都注明使用的候选库。

== 6.2 还检验了非正交构造
在幅值类中试验上三角和下三角剪切、双列向内或向外倾斜，以及符号共轭后的旋转。斜列的行列式为 $c^2 - s^2$，限制 $\| k \| lt.eq 12$ 保证可逆。剪切保持一个坐标，另一个只读一次加权和。其误差含交叉项，必须联合计价，不能套用上面的正交分离式。

#v(11pt)
#text(size:11.1pt,weight:"bold",fill:teal)[示意　X2 重构第一根基向量后，相对原 DC 列的增量]
#v(4pt)
#grid(columns:(1fr,1fr,1fr),gutter:6pt,align(center,block([#grid(columns:8,gutter:0.4pt,rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#f5f5f5")))#v(3pt)#text(size:9.4pt)[原基]])),align(center,block([#grid(columns:8,gutter:0.4pt,rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#bb572b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#c46f49")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#d49a80")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#e8d3c9")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#cfdfde")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#7fb0ad")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#428c88")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#217974")))#v(3pt)#text(size:9.4pt)[帧内 0 与 1]])),align(center,block([#grid(columns:8,gutter:0.4pt,rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#2e807b")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#a5c6c4")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#deb5a3")),rect(width:11pt,height:11pt,stroke:none,fill:rgb("#be6036")))#v(3pt)#text(size:9.4pt)[帧间 0 与 5]])))
#v(4pt)
#text(size:9.3pt)[8 × 8 正交余弦示例。绿色表示增大，棕色表示减小。颜色尺度相同。]

#pagebreak(weak:true)
= 7　失真、价格和路径的对齐
令 $N$ 是面积，$Q$ 为旧 CU 的亮度 QP。沿用历史代理 $ lambda = 0.57 thin 2^(\( Q + 0.25 \) \/ 3) \, quad w = N \/ \( 1024 lambda \) \, quad G = 100 frac(sum_i \( J_(i \, 0) - J_(i \, T) \), R_(upright(w i n d o w))) . $ 本文 $J$ 已除以 $lambda$，单位为等效 bit。每点分母用整个窗口的旧码量，未覆盖部分按零贡献，默认对窗口等权。

== 7.1 输入坐标
以存档整数反量化量带符号值 $y$ 为中心。原非零处使用 $x = y + T e_b$，其中 $T e_b$ 为已保存的局部误差投影，包含原搜索中的双边滤波影响。普通变换零位置用原误差做正交余弦数值投影，比例 $32 \/ sqrt(N)$。469210 个已占用低频坐标可交叉检查，同窗两种误差的投影差均方根最大为 2.12 个系数单位。使用两种误差的首要目的是暴露失配。

== 7.2 价格与有限幅值池
沿用 TQ9 的 80 组价格。按帧内外、位置、旧路径前四个已访位置的截断活动和、是否起始分组。显著性按状态池化 0 与 2，保留 1 与 3。正级有幅值费用及一位等价符号价。尾类 15 以上另付 $2 log_2 \( m \/ 15 \)$。计入状态相关的零价。反事实仅随当前相位和状态重算，活动键保持原样，不等同于真实 CABAC。

通常比较零、1 至 3、原幅值及 $floor.l \| x \| \/ \( 2 Delta \) floor.r$ 周围从 −3 到 +4 的正级，去掉重复并限制末位非零。$Delta$ 为反量化半步长。正交方案按转后的输入生成这个有限池。没有重建原有剪枝、全部语法合法性及模式反馈。

#pagebreak(weak:true)
= 8　求解最优路径和第二个可恢复字
给定所选基，先为每个位置、入口状态及奇偶类别取最低价。两种正级价格即使不同，只要奇偶相同，有限模型的未来读出就一致。令 $D_j \( s \, p \)$ 为该价。按 $ V_(j - 1) \( t \) = min_(s \, p : T_p \( s \) = t) { V_j \( s \) + D_j \( s \, p \) } $ 递推。普通低频模型固定第 15 位以上的量化字，保留从原路径推导的入口。已知输入、有限价格、固定活动键时，所有到达相同出口的前缀可共享后缀价格。

== 8.1 两个不同奇偶字的次序
要统计第二条不同奇偶路径时，对每个状态保留两项。设两组前缀费用已排序为 $a lt.eq a_2$ 和 $b lt.eq b_2$，合并后前两项为 $ min \( a \, b \) \, quad min \( max \( a \, b \) \, a_2 \, b_2 \) . $ 每个入口和奇偶字决定唯一轨迹。来自不同入边的奇偶字互斥，组内接相同边只增加共同费用。因此该合并保留正确的前两项。若关心的是指定的解码动作，必须用相应标签做分组，不能用两条不同路径冒充两种动作。

== 8.2 稀疏选基
单平面依次用绝对余量 $F$、相对余量、最低费用改善 $G$、$F + G$ 和受限余量打分。对每个平面取该准则最佳角度，再在全部互不相交的平面对中取分数和最大的组合。允许原基和仅一对，最多两次旋转。

两个平面的旋转可以交换，但 DQ 中同一条路径会同时访问两处。因此单平面的分数只能用来生成组合，组合得分重新跑同一有限递推。另以预测块四角的水平和垂直差确定反射方向为对照，读角点的开销并未计入主方案。

#v(15pt)
#grid(columns:(1fr,12pt,1fr,12pt,1fr),align:horizon,badge("16 个坐标","首个 4 × 4 区域"),[→],badge("120 个平面","所有不同坐标对"),[→],badge("1441 套基","每面 12 角加原基"))

#pagebreak(weak:true)
= 9　把选择费用分给多个系数
固定位置方案取普通变换块的扫描位置 0 至 3，或扩到 5。宽覆盖方案取最靠近扫描原点的四或六个已占用位置。两个集合都要求至少四个可用位置。前两位称目标对，接下来的两个或四个位置提供标签。扩展方案允许标签使用到第 16 个位置。跳过的零仍按原先后顺序更新 DQ 并计入零价。

对每个载体段出口 $s$ 和标签 $h$ 存储 $A \( s \, h \)$。目标对的价格是 $B_s \( T_h \)$。穷举两部分共同使用的兼容状态，从所有和中取最小。依赖整个标签的旋转在知道该标签的条件下单独求解，再检查候选确实产生所要求的标签。没有用未来信号决定当前 CABAC 概率。

== 9.1 近价替代是否增加
下表均为八个 LB 留出点等权。用活动段的总奇偶提取一位。短段利用两个状态位的异或，长段显式跟踪载体奇偶。入口固定时两种标签至多相差已知常量。近价指对立标签最低费用之差不超过 1 bit。

#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,right,right,),
    table.header([指标], [固定位置], [固定非零支撑],),
    table.hline(),
    [受评块], [26072], [128967],
    [短段近价比例], [11.05%], [1.37%],
    [扩到 16 个位置], [15.40%], [1.66%],
    [只允许翻标签并免费任选目标角度的节省上限], [0.06923%], [0.06961%],
  )]
  , kind: table
  )

最后一行允许免费保留原解，尝试翻转时再为目标对任意选角，仍要支付达到另一标签的联合费用。约束保持同一入口、固定价格和指定载体定义。这个上限没有计入原标签也旋转的机会，不能套到所有新基。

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

#pagebreak(weak:true)
= 10　哪些选择可以付得起
在两个互不重叠的平面上先比较方向，再允许两个平面共用标签。每面 17 种角度，含原基。还检查三个二元状态读出、按标签条件旋转载体对或目标对等 785 项规则。另用 10 种联合读出比较周期掩码、总奇偶、幅值高位和稀有事件。

== 10.1 显式选择
设为每块选择第二套基时，在未扣传递费用前可省 $g_i$。以概率 $p$ 理想编码第二套基，第一套基概率 $1 - p$。相对不发标志的旧规则，逐块节省为 $ max { log_2 \( 1 - p \) \, g_i + log_2 p } . $ 故先按 $g_i$ 降序排。固定前 $k$ 块改用新基时，最优 $p$ 为其加权占比。扫描所有切点并含完全关闭，得到该训练集在单一概率上的最优值。这是理想价，真实初始化与整数开销仍未付。

#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,right,right,),
    table.header([LB 留出，拟合窗预选一套备选基], [固定位置], [固定非零支撑],),
    table.hline(),
    [每次免费选旧基或备选基], [+0.09670%], [+0.40773%],
    [每个受评块都付一位], [−0.12772%], [−0.74487%],
  )]
  , kind: table
  )

在拟合窗，按理想概率优化后，固定位置最好为关闭，固定支撑最好仅 +0.00013%。付费时不能只对改用新基的块收一位，默认动作也需要可判定。

== 10.2 非正交方向
在目标对幅值均为 1 至 3 时，按两幅值及入口奇偶共 18 类分别拟合 51 种线性或符号条件基。其余字保留原方案。计入对旧赢家的损伤，加四分之一的新增替代余量，并在合并后重选。留出结果分别为 −0.00123%、−0.00243%。只优化新增余量时损失更大。

#pagebreak(weak:true)
= 11　主候选 X2 的构造
原变换块的最后一个处理位置为 0。用整个块经过所有幅值后的 DQ 出口 $s$ 作共同索引。每个可用出口最多有一套合成基。编码器只能按实际量化字抵达的出口恢复，不另传逐块模式位。

== 11.1 如何选择角度
固定目标出口 $s$，记原基到该出口的最低价为 $C$，其它出口最低价为 $R$，改变该出口的基后为 $C'$。单块精确增量为 $ G = min \( C \, R \) - min \( C' \, R \) = \[ R - C' \]_(+) - \[ R - C \]_(+) . $ 若原来其它出口获胜，只有新中心改善超过 $C - R$ 才能获益。若原出口获胜，改变造成的损失可由其它出口封顶。

对原来未获胜的该出口，计算其进入旧预算后可用余量的变化 $ A_tau = upright(bold(1))_(C > R) {"clip" \( C - R \, 0 \, tau \) - "clip" \( C' - R \, 0 \, tau \)} . $ 以 $tau = 1$ bit，对帧内与帧间分别在拟合窗等权 $G gt.eq 0$ 的规则中最大化 $A_tau$。该目标只衡量原先落后出口的机会。还要查看原赢家的损伤和两种标签同时可达的数量。

== 11.2 冻结结果
#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,right,auto,auto,right,),
    table.header([身份], [旋转出口], [帧间扫描对], [帧内扫描对], [k],),
    table.hline(),
    [X2 受约束的自由度], [1], [0、5], [0、1], [−2],
    [X1 直接按代理收益], [1], [0、5], [0、1], [−1],
    [X3 只看前四个坐标], [1], [0、3], [0、1], [−1],
  )]
  , kind: table
  )

其它出口沿用原基。X3 以节省和新增余量之和打分。全部在读出新留出结果前确定。本轮保留 X2 作为问题的主要回答，不把事后更高的数值改列为主值。

#v(13pt)
#note("恢复接口","状态 1 选择两列旋转，其余三态保留原列。状态由原幅值确定，因此旧图到状态 1 的路径不能免费保留旧语义。")

#pagebreak(weak:true)
= 12　编解码算法与数值例
== 12.1 实现衔接
+ 限于普通 DCT-II 且满足第 2 节条件的 TU。当前方向读已知帧内外标签。按 Current 生成主变换输入，保存原图每个终态的最低价和回溯。
+ 只在指定坐标对上执行 $R^T$。编码从高向低扫描，高于这两个坐标的部分可共用。低频后缀按新输入生成候选。只取新图出口 1，与旧图其它出口竞争。不能继续将旧图出口 1 解释成原基。
+ 按胜出字支付实际语法、符号和重建代价。真实实现必须同步末位置、整组跳过和状态更新。变换家族或末位置改变时需对所有合法分支重新比较。
+ 解码器先按原幅值及奇偶读出状态。常规位之后加上的余量是偶数，旁路区读取实际幅值。先依原规则处理符号预测，符号完全恢复后才按终态对带符号反量化值执行 $R$，随后逆变换。原有快速零区和单 DC 捷径须覆盖新激活位置。
+ 未启用时回到 Current。改动改变重建，需新版本或规范性标识，不能把旧码流静默按新规则解释。以上是接口设计，未接入 HHI。

== 12.2 一条可复算记录
FourPeople，LB，起点 96，QP27。普通子集第 3176 行，按 0 起算，8×16，$L = 2$。前三个目标坐标为 $\( - 244 \, 227 \, 230 \)$，$Delta = 80$。原字 $\( - 1 \, 2 \, 1 \)$ 到出口 0，去掉共同常数后的价格为 −70.16732。出口 1 原价格为 −69.57738。

取 $k = - 2$，$c = 1023 \/ 1025$，$s = - 64 \/ 1025$。新出口 1 的字 $\( - 2 \, 2 \, 1 \)$ 前两中心为 $\( - 321 \, 241 \)$，合成后约为 $\( - 305.33 \, 260.57 \)$。价格降为 −70.20746，较旧最佳节省 0.04014 bit。

#pagebreak(weak:true)
= 13　冻结后逐点结果
以下只列普通 DCT 子集对整个参考窗口的贡献。局部代理以原基同一有限搜索范围内的最优值为参照。正数代表节省，负数代表损失。

#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,right,right,right,right,),
    table.header([片名与位置], [QP22], [QP27], [QP32], [QP37],),
    table.hline(),
    [FourPeople 96，LB], [−0.01428%], [+0.00559%], [+0.02017%], [+0.02298%],
    [RaceHorsesC 32，LB], [−0.00304%], [+0.00084%], [+0.00385%], [+0.00238%],
    [RaceHorsesC 128，RA], [未测], [未测], [+0.00293%], [未测],
  )]
  , kind: table
  )

LB 两片在 QP22 都退化。以每个测试点等权，八点平均 +0.00481%。其正贡献合计 +0.05545 个百分点，负贡献合计 −0.05063 个百分点。按总参考比特加权则为 −0.00142%。不能把中高 QP 的变化推到低 QP。

== 13.1 其它范围
#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,right,right,right,right,),
    table.header([X2 统计口径], [等权 %], [首帧贡献], [后续帧贡献], [预留标识后 %],),
    table.hline(),
    [拟合 12 窗], [+0.00162], [+0.00137], [+0.00025], [−0.00613],
    [开发 5 窗], [+0.00568], [+0.00332], [+0.00237], [−0.00494],
    [留出 LB 8 窗], [+0.00481], [+0.00324], [+0.00157], [+0.00021],
    [留出 RA 1 窗], [+0.00293], [+0.00259], [+0.00034], [−0.00210],
    [全部 LB 21 窗], [+0.00504], [+0.00297], [+0.00207], [−0.00220],
    [全部 RA 5 窗], [−0.00332], [−0.00017], [−0.00315], [−0.01050],
  )]
  , kind: table
  )

标识是假设 LB 每窗 24 bit、RA 每窗 48 bit 的敏感性情景。末两行含拟合与开发，不能与前四行相加。

#pagebreak(weak:true)
= 14　原有选择损失与新增选择
八个 LB 留出点，49192 个受评块。X2 触发旋转的块数为 23132 个，原出口为 1 的块数为 23266 个。原本属于其它出口而切到 1 的有 273 个，反向有 407 个。完全相同的出口也可能改变幅值或符号。

#figure(
  align(center)[#table(
    columns: 2,
    align: (auto,right,),
    table.header([对照], [等效节省 %],),
    table.hline(),
    [对所有出口使用同一旋转], [−0.00421],
    [按原赢家所在的大类重选类内最优字], [+0.00035],
    [允许在旋转类与其余三类之间再次竞争], [+0.00481],
    [完全免费逐块从两图中任选], [+0.09478],
    [两图逐块任选并对每块计 1 bit], [−0.48222],
  )]
  , kind: table
  )

隐式选择在本范围内优于整批应用同一旋转。但即使免费任选这两套基，也达不到 0.20%。重新竞争贡献 +0.00446 个百分点。这里的第一类仅为出口 1，另一大类允许在其它三个出口之间选择。

== 14.1 更多选择不一定有价值
X2 对原落后标签新增余量为 +0.00151 个百分点。但将已领先的该标签可能失去的余量也算入后，单标签总变化为 −0.04735 个百分点。两个标签都在旧预算 1 bit 内的块数从 3329 降至 3293。假定另一任务等概率需要其中一类，$V_1$ 的净变化仅 +0.00022 个百分点。

以不计亏损的新增余量选基，Xfree 的新增余量达到 +0.02070 个百分点，主任务却损失 2.35301%。以完整第二条奇偶路径的余量选两次公共旋转，F0 在留出也损失 0.87346%。以直接代价选公共旋转的 RD0 节省 0.00485%。这些对照否定了“只要有更多低价备选就会节码”的假设。

#v(11pt)
#lane("有利块贡献",0.9241,"+0.05545%",teal)
#v(6pt)
#lane("损失块幅度",0.8439,"−0.05063%",rgb("#ad542a"))
#v(6pt)
#lane("相抵后",0.0802,"+0.00481%",blue)
#v(3pt)
#text(size:9.4pt)[条长表示绝对量，标尺上限为 0.06%。]

#pagebreak(weak:true)
= 15　不遍历整张表，怎样约束最优值
允许帧内和帧间分别为四个出口独立指定一个平面和角度，或保持原基。每一类有 $1441^4 = 4311773343361$ 张表。只要求每个出口的基跨所有测试点共享，暂不要求表在训练集上选定。它严格包含 X1、X2、X3。

对块 $i$、出口 $s$、基 $a$ 定义 $g_(i s a) = r_i - C_(i s) \( T_a \)$。一张表 $f$ 的总体节省为 $ G \( f \) = sum_i w_i max_s g_(i s f \( s \)) . $ 本节 $w_i = 100 \/ \( N_P R_i \)$ 为点级归一权重，$N_P$ 是本组窗口数，$R_i$ 取所在窗口全部参考 bit。

== 15.1 价格分解上界
任给每个块一个数 $mu_i$，有 $ max_s u_s lt.eq mu_i + sum_s \[ u_s - mu_i \]_(+) . $ 如果所有值都低于该数则显然成立，否则右侧至少包含最大值的超出部分。代入、累加，再把每个出口独立取最大，得到 $ max_f G \( f \) med lt.eq med sum_i w_i mu_i + sum_s max_a sum_i w_i \[ g_(i s a) - mu_i \]_(+) . $ 左侧只有一张共同表。右侧只需求四组 1441 列加权总和。原基同一字的终态是唯一的，解码器无法同时享受来自多个出口的好处，取正项和因此放宽了条件。

== 15.2 何时能取得等号
如果每个块的价格在某张表的第一、第二高节省之间，第一步逐块取等。若该表的四个动作又分别最大化右边对应的列和，整张表就是全局最优解。否则可以保留已找到的表作为下界，任何一组价格给出上界。后续搜索价格只改变上界松紧，不影响不等式。

#v(10pt)
#note("设计含义","如果连放宽后的上界仍低于目标，继续微调同一表内的角度就无力跨过该界。应检查端点之外还能读取什么，以及允许改变的支撑范围。")

#pagebreak(weak:true)
= 16　用数值证据夹住整张表的最优值
先固定其余三个出口，每次选择能使真实有限目标最大的一个出口动作，最多四轮。该表提供可实现下界。再在该表逐块前两项之间初始化价格，找出正项和最大的竞争列，在最多十轮内对违反条件的列作次梯度更新并投影回区间。只保留上界最低的价格，最后不依赖收敛假设，重新检查全部列。

#figure(
  align(center)[#table(
    columns: 4,
    align: (auto,right,right,right,),
    table.header([事后范围], [最佳已找到表 %], [独立复核上界 %], [单个出口可变的最优 %],),
    table.hline(),
    [拟合 12 窗], [0.00664], [0.01164], [0.00473],
    [开发 5 窗], [0.01567], [0.01653], [0.00960],
    [LB 留出 8 窗], [0.00926], [#strong[0.01097]], [0.00704],
    [RA 留出单点], [0.01738], [0.02750], [0.00580],
  )]
  , kind: table
  )

上界按五位小数向上保留。每行单独在该批数据上求界。事后可达值不代表对新序列的预期。此前采用简单价格的 LB 上界为 0.02015%，优化价格进一步缩小了不确定范围。

== 16.1 复核方法及边界
独立程序以另一种转移顺序和直接有理旋转公式重算。两实现比较 682947540 个块、角度、出口组合，包含原基和不可达项，不可达使用同一哨兵。有限结果的最大绝对差约 $1.17 times 10^(- 10)$ bit。将节省按百万分之一 bit 向上取整并再留一单位，极负值向上截断。对每个出口的全部列用有理数累计，分子分母保存在 exact\_bound.csv。

这是对程序求得的离散价格表的上界。没有证明浮点输入与真实视频信号等价。多平面叠加、改变末位置、非 DCT 主基、改变预测和真实闭环均在界外。

#v(13pt)
#lane("初始共享表上界",0.80564,"0.02015%",blue)
#v(7pt)
#lane("逐块价格优化后",0.43846,"0.01097%",teal)
#v(7pt)
#lane("事后已找到的表",0.37048,"0.00926%",teal)
#v(4pt)
#text(size:9.4pt)[八个 LB 留出点，横轴上限为 0.025%。上界数值向上保留，条长取计算值。]

#pagebreak(weak:true)
= 17　定点近似与滤波误差
有两种复核要分开。第一种在原局部投影中选定量化字，然后固定同一字重算整数合成和其它失真。第二种允许换失真模型之后重新选字，后者对该模型更有利。两者都不是原生编码器运行。

#figure(
  align(center)[#table(
    columns: 2,
    align: (auto,right,),
    table.header([X2，LB 八个留出点], [节省 %],),
    table.hline(),
    [代理最优，浮点正交], [+0.00481],
    [取相同量化字，合成取整], [+0.00481],
    [取相同量化字，Q12 矩阵及合成取整], [+0.00480],
    [保持上述 Q12 决策，换旧滤波后误差投影], [−0.01640],
    [直接以旧滤波后误差投影重选], [−0.01558],
    [局部和最终误差投影按 3∶1 混合后重选], [−0.00060],
  )]
  , kind: table
  )

浮点基准由失真等效 +0.00383% 与代理价格 +0.00098% 构成。两套基最终选出的带符号字在 752 个块上不同。换格点改变一个位置的误差时，除了价差很小的路径外，大部分块仍沿用原字。

== 17.1 价格敏感性
以平滑幅值费用替代主价，局部结果升至 +0.00975%。完全不分状态的分段幅值价得到 +0.00833%。若使用原图减已选预测的直接余弦投影重新选字，可得 +0.00950%。这一输入不等于搜索现场。

对出口 1 的每次使用另加 0.01、0.025、0.05 bit，再让两种选择竞争，结果分别为 +0.00163%、−0.00313%、−0.01107%。新增项是对失配或未计开销的压力测试，并非规定要传递的标志。

#v(14pt)
#note("投影限制","滤波后误差是旧信号在另一度量中的读数。没有重新运行滤波器，也没有观测新表示改变后续预测或滤波参数的影响。")

#pagebreak(weak:true)
= 18　决策信息是否能降低计算量
设原基出口 1 价格为 $C$，其它出口最低为 $R$，新基出口 1 为 $C'$。不复核时只能用其它出口。复核可省 $B = \[ R - C' \]_(+)$，假设一次计算换算成本为 $k$，是否复核由 $Delta = B - k$ 的条件均值决定。若已有信息是 $S$，新增信息是 $Z$，在相同合法动作集上新增最优价值为

$ 1 / 2 (bb(E) \| bb(E) \[ Delta divides S \, Z \] \| - bb(E) \| bb(E) \[ Delta divides S \] \|) . $ 因为最优期望收益为条件均值的正部，使用 $\[ u \]_(+) = \( u + \| u \| \) \/ 2$ 后两式相减，一次项抵消。这是决策信息的价值。预测精度提升但未改变选择时，该价值可为零。

== 18.1 两种复核策略
只读帧内外作为 $S$。新增已付费的出口价差 $C - R$，按 −8、−4、−2、−1、−0.5、0、0.5、1、2、4、8 分档。在拟合窗估计每档是否值得复核。在相同拟合样本上，直接决策和条件均值绝对值公式的差小于 $10^(- 9)$ 个百分点。

LB 八个留出点，取假设成本 0.05 bit。使用价差后平均调用 56.49%，未扣成本时局部节省 0.00423%。计入计算折价后，结果从 −0.02404% 改善到 −0.01236%，相对决策价值为 0.01168 个百分点。新增信息缓解了不恰当调用的损失，仍不足以覆盖开销。

== 18.2 不依赖样本的安全门限
若能证明 $C - C' lt.eq B_max$，且 $C - R gt.eq B_max$，则新基价格不会更低，可以跳过。真实 HHI 的符号和预算状态还未获得这样的普遍界。第 19 节的门限仅作经验预算研究。

#v(12pt)
#note("一个边界例子","两个入口有相同的预测类型。复核净值分别是 0.3 和 −0.2 bit，各占一半。只看类型会全部复核，平均净值 0.05 bit。若出口差价恰能区分两者，只复核第一类，平均净值 0.15 bit，新增决策价值为 0.10 bit。")

#pagebreak(weak:true)
= 19　编码端和解码端能否守住 2%
换基只触及前几个低频位置。若高频前缀已算好，且其状态没有依赖待选方向，编码器可以共用前缀。令 $C - R$ 高于门限时不复核、直接选非旋转出口。下表记录 LB 留出点按块统计的额外后缀列数，分母是该组全部被分析的 1275348 列原扫描区间。

#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,right,right,right,right,),
    table.header([门限 bit], [复核块数], [额外列], [占原列数], [毛节省 %],),
    table.hline(),
    [0], [23266], [51404], [4.03%], [0.00316],
    [0.5], [24112], [55895], [4.38%], [0.00368],
    [1], [25035], [60716], [4.76%], [0.00409],
    [2], [27228], [72381], [5.68%], [0.00462],
    [不限], [49192], [173887], [13.63%], [0.00481],
  )]
  , kind: table
  )

假设这些列等价于原列，原可复用工作的整机占比为 $p$，其它开销为 $h$。门限 2 的必要估算条件为 $0.05675 p + h lt.eq 0.02$。若 $h = 0$，$p$ 至多约 35.2%。实际还需保存前缀、第二组回溯、比较及处理未选试算。若按 0.20% 对应 2% 的比例继续收紧，即使把 0.00462% 当作实际收益，预算也只约 0.046%。

== 19.1 解码资源
X2 的两个常量可存成 Q12 整数 4088 与 −256。一次合成可用四次乘法、两次加减和两次带舍入移位，或用常数移位加减。10 位研究样本可用有符号 32 位中间量，之后恢复动态范围。共享出口时至多保留两位逻辑状态，若未暴露接口则须额外提取。没有逐 bin 反馈或参考帧访问。存在从末位符号恢复到逆变换之间的依赖。未用公共优化抵扣，也没有实测整机耗时。

#pagebreak(weak:true)
= 20　证明、独立数值检查与研究判断
#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,right,auto,),
    table.header([Lean 4.36.0 文件], [命题数], [检查内容],),
    table.hline(),
    [Basis.lean], [14], [有理旋转、转置计价、斜列可逆、误差变化],
    [Value.lean], [21], [有效余量、次优路径、替换损失、任务价值],
    [Freedom.lean], [13], [DQ 标签恢复、零组、异或补偿及结合律],
    [Dual.lean], [14], [共同表的价格分解、合计上界与取等条件],
  )]
  , kind: table
  )

只依赖 Std，以整数和消去分母的恒等式核验。逐条输出公理，无跳过证明。Lean 没有形式化全部统计模型、浮点实现、原生码流或时间。

另一套标量计算在 60 个小问题中穷举 34090 条幅值序列，对照两平面价格、所有中间出口与共同奇偶。独立 Python 回溯与有限递推的各出口价格相符。全部 26 窗输入逐项核验旧量化级、整数反量化中心、空段和参考流身份。17 窗的最终误差文件另有先前摘要，其余 9 窗新记摘要，与旧非零误差投影交叉核对，不能声称具有同样的独立历史校验。

== 20.1 最值得保留的结论
共享索引只有在原赢家继续可用、替代足够便宜且另一个任务确实需要它时才有价值。单看候选数，可能反而选出更差的基。两组独立数值核验把本轮共享旋转的范围压到远低于 0.20%。

仍有研究价值的问题是改变可选支撑本身。可在保持默认低价路径的条件下，尝试让新的基向量改变末位置、跨组非零布局和联合重建方向。先用本报告的上界检查候选库，再决定是否投入工程工作。跨主基、跨块或新增码字方案不受这里的上界约束。本轮没有为任何方案启动实际编解码。

#v(12pt)
#note("独立复算","证明包只依赖 Lean 4.36.0 的 Std。完整材料中的 reproduce.sh 可复算冻结点和全部开发表，无需 HHI 可执行文件、原始视频及码流。")
