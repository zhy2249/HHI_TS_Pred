# E9.15　旁路余数及符号

[报告](../../../atg_e9/23_bypass.md) · [身份及程序摘要](catalog.json) · [冻结条件](frozen.json)

2026-12-17。LB_HIGH，NumSignPred=4，连续短窗，QP22/27/32/37。主组和异位位置沿用[上一阶段](../part8/README.md)。参数拟合使用 fit、transfer。选择使用 main、classB、history、dev32。冻结后使用 hold、extra、unseen32、freshB、market。以往实验片名已知，不宣称全新盲测。未启动全帧。

- [余数计数](rice_count.csv) · [余数码长](rice.csv)。层 0 只有调用点与 Rice 参数，层 1 增加亮度或色度及帧内或帧间，层 2 再增加上一同类码字类别。perm 和 fit_saved 是用拟合组冻结的排列和前缀码节省，opt_perm 与 opt_saved 为各窗口免付模型描述的事后最优，fractional 是长度放松的上界。正数为节省。百分比以 Current 净位数总和归一化。不是 BD-rate。
- [诊断器拟合组](training.csv) · [评估组](observations.csv) · [名义预测逐点](phase_points.csv) · [分组名义代价](phase_totals.csv)。诊断器只读原始 Current 码流。order 为 0、1、2 依次表示原顺序、幅值降序、邻域优先。width 为可用特征列数。absolute 和 unit 按幅值大于一、等于一分解。数值表示减少的名义位数，保留首帧和其它帧。每个符号的单独概率与实际 CABAC 价格可能不同。
- [逐点](s15_points.csv) · [曲线](s15_curves.csv) · [分组](s15_means.csv) · [单点替换](s15_qp.csv) · [MarketPlace](s15_market.csv)。每个完整位置四点，三分量独立积分后按 6:1:1 加权，再对片名等权。负值为节省。逐点净位数排除哈希 SEI，文件总量另记。MarketPlace 单测 QP37。integer_readback 表示按给定事件及请求行完成算术反读，未经原生解码，PSNR 沿用同一决策的 Current。其余状态沿用上一阶段。
- [代价分解](s15_cost.csv)。各方案分别对 S14-26，tested 是直接符号数，applied 是非零修正数。local 是替换符号本身的整数子区间价格差，feedback 记录未替换路径上的累计变化，net_price 是两者之和。raw_saved 是实际熵子流节省，net_saved 与 file_saved 分别为净位数和全文件节省，正值为节省。模型描述及部署时延另行考虑。
