# E9.16　共享残差与分批更新

[数学证明](../../../atg_e9/24_drift.md) · [算法、计时及建议](../../../atg_e9/25_score.md) · [构建和回退](../../../atg_e9/26_build.md) · [身份](catalog.json) · [冻结参数](freeze16.json)

2026-12-17。按用户更新后的要求，解码时间上限为同条件重训练 Current 的 108%。旧版记录仍保留原评价标准。仅短窗，无正式全帧结论。LB_HIGH，NumSignPred=4，步长 1，QP22/27/32/37。CE3 为 RaceHorsesC 224、FourPeople 512 各三帧。B3 为 BasketballDrive 192、Cactus 96 各三帧。CE32 为七片 C/E 各 32 帧。B8 为 RitualDance 256 连续八帧。CE3alt 为 RaceHorsesC 160、FourPeople 448 各三帧。C32alt 为 RaceHorsesC 128 起 32 帧。MarketPlace 160 起三帧仅 QP37。

参数拟合为 fit、transfer，开发为 main、classB、history 及 dev32。hold、extra、unseen32、freshB 与 market 在参数冻结后使用。这些片名在先前阶段已知。CE32dev 只指五个开发位置。S16-31 至 35 的标识依次是 main、batch、light、expand、expandB，逐点表统一加 s16_ 前缀。

## 曲线和构建证据

- [方法点](s16_points.csv) · [直接曲线](s16_curves.csv) · [平均](s16_means.csv) · [类别](s16_class.csv) · [单点替代](s16_qp.csv) · [MarketPlace](s16_market.csv)。11 种方法，15 个四点位置，660 个方法点，825 条直接比较，3,300 项单点替代。三分量各自 PCHIP 积分，按 6:1:1 合成后在相同组内片名等权。单点替代只变一个参考点，不相加。bits 不含哈希 SEI，file_bits 为文件总量。保持原有 Current 曲线质量。
- [原生编码](native.csv) · [逐窗重建](checks.csv) · [兼容性和模式](gates.csv)。native_current 代表原始参考编码，native_exact 是独立编码与重写逐字节一致，integer 为重写，replayed_decoded 表示重写并已原生解码。当前五档各 61 个窗口、1,131 帧。此前方法核对旧摘要。原生编码点并行执行，未作为正式计时。gates 包含预期拒绝未知标记、无效控制及帮助命令的返回值。
- [首帧与其余帧](s16_pieces.csv) · [访问和区间价](visits.csv) · [独立改变准入](extra.csv) · [交互对照](interaction.csv)。visits 中 count 为常规位数，visits 为节点调用，eligible 为不考虑上个树单元的小节点压力时允许高档的数量，added 是相对原条件增加的机会，changes 为新增修正引起的有效行变化次数，price 为常规位整数区间价格，bits 为包含旁路和终止的实际熵载荷。首帧不发生帧间参考读取。ref 是 S14-26，extra 只改变观测条件。后者为离线控制，使用研究标记计价。A 分析表中有一个 MarketPlace 单点，未进入积分。

## 开发消融与数学复核

- [同窗排除和名义收益](nominal.csv) · [按位置与语法族拆分](nominal_groups.csv)。名义节省为正。先以 S14-28 检查不同历史信号能否辨别误差。字段 past、same、others 依次为固定 64 次本族窗口的全体、本编号和其它编号。history 同时读多个历史，joint 再加当前概率与状态特征。每个条件的回归器独立学习。
- [S14-26](proj26/proj26_means.csv) · [S14-28](proj28/proj28_means.csv) · [S14-30](proj30/proj30_means.csv)。三个子目录分别包含同父版本的 points、curves、means、qp 表。十一种寄存器组合使用临时标记，状态估计由相同拟合分组学习，开发数据只用于选择。
- [120 行整数积上界](bounds16.csv) · [精确枚举和交叉核验](law16.json)。运行完整包的 check_law16.py 可以重复执行精确小规模枚举与独立 Python 整数对照。

## 原生解码时间

[三帧](pilot16/means.csv) · [32 帧首批](long16/means.csv) · [B 八帧](ritual16/means.csv) · [32 帧补组](plus16/means.csv) · [32 帧复测](repeat16/means.csv)。各批 all.csv 含 144 条 CPU 秒、程序和输入摘要、轮次、顺序及检查帧数。points.csv 为每点六次的中位数和极值。以同一批 Current 各点中位数之和为分母。首批出现共同波动，额外复测在首批结束前决定。没有删掉任何一轮，补组使用另外两个候选，与复测用途不同。
