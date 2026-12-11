# R57 · 参考图反馈与正常模式决策的因子对照

R54 在锚点图像和分块保持时，独立 FourPeople QP27 计算得到 −0.19% 左右的 J；实际正常启用后却为 +1.322%。同一方法在 BQMall QP32 实际为 −1.845%，且 V 的相同质量工作点码率升高。对所有窗口套用同一缩放系数没有事实基础。先保持现有算法及概率不变，分开在 I 图和后续图启用编码端的路径重选。四臂为只用 R48、I 图重选、非 I 图重选、全图重选。全、I 两臂必须复现同一第一张 I 图；非 I、R48 两臂的第一张 I 图也必须一致。记录各期真正输出的样本、率及 λ，计算交互项 J(all)−J(I)−J(B)+J(R48)。

另对相同源上的实际基线与活动输出，核对重建前的预测/残差变化、匹配的空间区域和后续参考关系。原生支持的两类阶段由图的真实 slice 类型定义，免去按序列手选。模型分析如何区分当前局部改动和随参考图传播的变化，不把两种效应假定为可线性相加。[精确交互式、前缀及预测扰动](../../lean/TSPred/ReferenceFeedback.lean)

## 已验证的预测/残差分解
四个实测窗口的每个亮度预滤波像素均可由其实际预测、残差、裁剪和逆 LMCS 复现。按相同源像素交叉组合两种预测及两种残差，另计交互项，三项之和等于原生预滤波 SSE 的实际差。FourPeople 的总差 +9,175,403，残差相同而预测改变的区域内为 +9,855,913；BQMall 相应为 −16,676,209 和 −15,614,956。Johnny 相应为 +13,793,334 和 +11,647,040，KristenAndSara 相应为 −83,793,604 和 −77,992,611。参考使用量按真实 motion-buffer 引用采样，而非只看 RPL 中列出的地址。零运动占参考面积的比例依次约为 79.4%、0.1%、63.3%、57.4%；最后一个窗口与另两个 E 窗方向相反，单一静止比例无法决定收益。双向使用两个不同参考时分别计量，交互数据不得解释为唯一因果分配。[逐图区分](results/r57_feedback/pixel_reference/pictures.csv) · [实际参考引用](results/r57_feedback/pixel_reference/motion.csv) · [汇总](results/r57_feedback/pixel_reference/summary.csv)

## 两序列因子结果
FourPeople QP27 的 N、I、B、A 整窗 J 分别为 −0.0521%、+0.2433%、−0.1886%、+1.3222%，交互项 +1.2153%。BQMall QP32 相应为 −0.0064%、−1.0880%、−1.6079%、−1.8452%，交互项 +0.8442%。首图按预注册的相同历史要求核对了真实 MD5、分量质量、码量。输入依赖很强的 I 图与后续改选不能独立相加。按该证据冻结 B-only 控制，继续测试独立内容及另一个时间区间。[逐期 R/D 与完整交互](results/r57_feedback/two_sequences/points.csv) · [逐 POC](results/r57_feedback/two_sequences/pictures.csv)

## 冻结 B-only 的额外时段

在先前未用于选择 I/B 规则的 Johnny QP32，B-only 仍为 +0.6858%，低于全图干预的 +1.3191%。PartyScene 的另一区间 QP37 从 +0.9991% 变为 −0.3359%。结合原两个窗口，保留 I 图路径减小了当前观察到的三条退化，但不能保证每个序列改善，尚无正式全帧判断。[Johnny](results/r57_feedback/johnny_B/points.csv) · [第二时段 PartyScene](results/r57_feedback/partyscene_second_B/points.csv)

## 扩展的冻结规则复核

RaceHorsesC QP27 非 I 重选实发减少 3,432 位，整窗加权失真增加 4,713.40 等效位，净 J +0.07825%。KristenAndSara QP37 仅 4 个最终 TU 改变终态，闭环 J +0.93247%，全图干预曾为 −3.8069%。这两次均已独立解码。仅限制到非 I 图还不能消除反馈，故不依靠该规则单独启动全帧测试。[RaceHorsesC](results/r57_feedback/race_B/points.csv) · [KristenAndSara](results/r57_feedback/kristen_B/points.csv)

## 给脚本窗口的交接单

1. 本地 ts_r57，与 R54/R56 同一算法、同一重训练 Current。
2. 保持 R48 启用，做仅 I、仅非 I、全开、全部关闭四种编码侧控制。
3. 源序列、启动区间、QP、编码和解码身份及首图对照分别核验。
4. 首批针对已观察到相反闭环方向的 BQMall32 与 FourPeople27，评价不外推到其他素材。
5. 实际 J、R、三分量 D 及交互项按 POC 和参考周期登记。
6. 异常首先核对空干预码流、候选缓存与真正状态，再据反馈修正算法。
7. 尚有显著未解释偏差时不启动全帧。
