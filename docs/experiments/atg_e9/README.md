# E9　统一信息表示与实际编码效率

2026-12-17 启动。阶段目标为相对重训练 Current 的 B/C/E 综合 6:1:1 BD-rate 不高于 −1.5%，挑战 −2%。−1.2% 为研发节点。用户在 E9.16 将解码开销放宽至 8%。以同轮、同核、同构建条件和相同工作量的重训练 Current 解码 CPU 时间为 100%，后续允许上限为 108%，105% 和 103% 保留为更低开销参考。单列低 QP 高负荷点和每批波动，原有报告保留当时口径。E85-M 是增量对照。

主评价采用 LB_HIGH、NumSignPred=4、QP22/27/32/37、步长 1。正式全帧需另获用户授权。若获批准，固定从帧零开始，B 为 MarketPlace、RitualDance、Cactus、BasketballDrive、BQTerrace，C 为 BasketballDrill、BQMall、PartyScene、RaceHorsesC，E 为 FourPeople、Johnny、KristenAndSara。按完整序列各自 Y/U/V 公共质量区间的 PCHIP 对数码率积分计算三项 BD-rate，按 (6Y+U+V)/8 加权，最后十二片名等权。每个参考各自直接积分。项目另有站点默认抽样口径，禁止与全帧混合。缺失点不补，不把不同位置拼成单条曲线。额外配置独立登记。按 HHI 汇总口径排除画面哈希 SEI，另记文件总长，计入算法信令、载荷、转义和结束。编解码共同优化须对双方同时启用或均关闭。

[第一轮诊断](01_probe.md) · [原始比较明细](../results/atg_e9_20261217/part0/README.md)

[E9.1–2　参考图信息与有限条件表](03_temporal.md) · [数据和来源](../results/atg_e9_20261217/part1/README.md)

[空间教师与受限模型](02_geometry.md) · [硬件及时序依赖](04_dependence.md)

本阶段持续追求净编码收益。按需分离新增机制的贡献、可获得时刻、关键路径和可替代信息。尚不单设硬件验收门槛。

[E9.3　块尺度条件与跨语法计算分配](06_relative.md) · [数据和来源](../results/atg_e9_20261217/part2/README.md)

[独立构建、模式与预检交接](05_build.md)

[E9.4–8　多源预测与原生核验](08_fusion.md) · [数据和来源](../results/atg_e9_20261217/part3/README.md)

[累积误差、运动对齐、标签和幅值](07_sources.md) · [S8 构建和交接](09_build.md)

[E9.9　预测预算和载荷价格界](10_budget.md) · [数据和来源](../results/atg_e9_20261217/part4/README.md)

[S9 构建与脚本预检](11_build.md)

[E9.10　按前缀选择参考图观测范围](12_stencil.md) · [数据和来源](../results/atg_e9_20261217/part5/README.md)

[S10 源码及脚本交接](13_build.md)

[E9.11–12　独立片名、主动信令与等价实现](15_ritual.md) · [数据和来源](../results/atg_e9_20261217/part6/README.md)

[主动修正](14_signalling.md) · [实现审查与预检安排](16_review.md)

[E9.13　末位置几何与风险集校准](18_spectrum.md) · [数据和来源](../results/atg_e9_20261217/part7/README.md)

[风险集推导](17_risk.md) · [S13R1 独立构建](19_build.md)

[E9.14　联合校准与中心标签](21_joint.md) · [数据和来源](../results/atg_e9_20261217/part8/README.md)

[价格边界与证明](20_price.md) · [S14 独立构建](22_build.md)

[E9.15　旁路位与符号关系](23_bypass.md) · [数据和来源](../results/atg_e9_20261217/part9/README.md)

[E9.16　共享预测误差和分批更新](25_score.md) · [数据和来源](../results/atg_e9_20261217/part10/README.md)

[共享误差与分批偏差证明](24_drift.md) · [S16 独立构建](26_build.md)

[E9.17　高密度区域的开销与收尾](27_close.md) · [数据和来源](../results/atg_e9_20261217/part11/README.md)

当前仅有阶段证据，未完成正式目标。所有新增源码与运行文件位于 E9 隔离工作树，在程序身份冻结前不作为正式测试版本。
