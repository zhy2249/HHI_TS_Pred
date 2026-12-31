#page(header:none,footer:none)[
#v(6pt)
#text(size:11pt,fill:teal,weight:"bold")[TQ17    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(19pt)
#text(size:23pt,weight:"bold")[让量化路径传递变换基选择信息]
#v(9pt)
#text(size:16.6pt,weight:"bold")[TQ12 与 TQ16 的单 TU 联合构造]
#v(8pt)
#text(size:11pt,fill:teal)[原始重训练 Current　/　四状态 DQ　/　数学推导与历史样本复核]
#v(17pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:12.8pt,weight:"bold")[可以隐式传递两位。实际收益仍取决于可用的量化路径。]
#v(5pt)
#text(size:11pt)[留出九窗主估计节省 0.203%，原最终误差复核为 0.118%。隐式传递自身贡献约 0.150 个百分点。未测实际 BD-rate，尚未证明整机开销在 2% 内。]]
#v(19pt)
#text(size:12.5pt,weight:"bold")[九窗等权的独立对照]
#v(5pt)
#text(size:10.3pt)[单位为等效码率节省百分比，正值代表改善。三种口径使用同一批候选。]
#align(center)[#set text(size:10.5pt)
#table(columns:(49mm,28mm,34mm,34mm),align:(left,right,right,right),inset:7pt,
table.header([方法],[主估计],[局部误差],[最终误差]),
[只隐藏编号 B0],[0.1508],[0.1381],[0.0972],
[只换条件基 Cg],[0.0534],[0.0459],[0.0199],
[联合规则 D0],[#text(fill:teal,weight:"bold")[0.2034]],[0.1818],[0.1175],
[一次前驱替换],[0.1762],[0.1542],[0.0901])]
#v(17pt)
#block(inset:12pt,fill:rgb("#f0f4f7"),width:100%)[
#text(size:11pt,weight:"bold",fill:teal)[从同一份信息中恢复两个答案]
#v(6pt)
#text(size:10.6pt)[保留 DQ 终态，再用三周期列归约奇幅值位置。两者共同决定编号和合成基，不新增跨 TU 状态。每个激活字少付两位，同时必须扣除换字产生的损失。]]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[26 个历史窗口　·　837 个图像观察　·　57 条 Lean 命题　·　44 张复算表]
#v(4pt)
#text(size:9.5pt)[仅分析原有数据。分列窗口内 I 帧和 B 帧，未以 I 帧代替独立 AI 配置实验。]
]
