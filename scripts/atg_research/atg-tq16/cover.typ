#page(header:none,footer:none)[
#v(6pt)
#text(size:11pt,fill:teal,weight:"bold")[TQ16    /    统一信息表示与视频编码]#h(1fr)#text(size:10pt)[2026.12.22]
#v(6pt)
#line(length:100%,stroke:1pt+teal)
#v(18pt)
#text(size:24pt,weight:"bold")[能否直接替代现有 MTS？]
#v(8pt)
#text(size:16.5pt,weight:"bold")[概率分布、量化格点与可恢复的变换基]
#v(9pt)
#text(size:11pt,fill:teal)[重训练 Current　/　真实信号与离线重选　/　四状态依赖量化]
#v(18pt)
#block(width:100%,inset:14pt,fill:rgb("#e6f3ef"),radius:4pt)[
#text(size:13pt,weight:"bold")[保留帧内方向信息，只替换少数状态与编号的组合]
#v(6pt)
#text(size:11pt)[完全换基在留出窗口中退化。局部替代在同一批候选上的估计为节省 0.035% 至 0.083%，以原最终误差复核的指定值为 0.007%。现有证据不足以认定节省 0.20% 且额外复杂度在 2% 内。]]
#v(17pt)
#text(size:13pt,weight:"bold")[三种设计的表现]
#v(5pt)
#text(size:10pt)[9 个留出窗口的指定情形，单位为等效码率百分比。正值为节省，负值为损失。]
#v(6pt)
#align(center)[#set text(size:10.6pt)
#table(columns:(47mm,32mm,34mm,34mm),align:(left,right,right,right),inset:7pt,
table.header([方案],[主估计],[局部误差],[最终误差]),
[全部替代 F],[−0.5905],[−0.8202],[−1.2373],
[局部替代 RP],[#text(fill:teal,weight:"bold")[+0.0606]],[+0.0456],[+0.0073],
[扩大替代 P4R6],[+0.1513],[+0.0752],[#text(fill:rgb("#a14e2c"))[−0.1145]])]
#v(18pt)
#block(inset:12pt,fill:rgb("#f0f4f7"),width:100%)[
#text(size:11pt,weight:"bold",fill:teal)[同一个显式编号如何选择多种变换？]
#v(7pt)
#text(size:10.6pt)[编码端为不同矩阵求解量化路径。解码端先读取幅值，从已有 DQ 状态恢复地址，再用显式编号确定一对基。每个块最终只执行一次逆变换。旧赢家损失必须扣除。]]
#v(1fr)
#line(length:100%,stroke:0.7pt+light)
#v(6pt)
#text(size:10pt,weight:"bold",fill:teal)[26 个历史窗口　·　113,063 个 MTS 赢家　·　68 条 Lean 命题　·　40 张复算表]
#v(4pt)
#text(size:9.5pt)[没有开展实际编解码、码流回放或整机计时。表中收益不能当作实测 BD-rate。]
]
