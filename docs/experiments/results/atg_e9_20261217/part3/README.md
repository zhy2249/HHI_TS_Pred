# E9.4–8　多源表示的结果明细

[信息来源与消融](../../../atg_e9/07_sources.md) · [理论与原生结果](../../../atg_e9/08_fusion.md) · [源码及预检](../../../atg_e9/09_build.md) · [程序记录](catalog.json) · [预留数据和参数摘要](freeze.json)

统一 LB_HIGH、QP22/27/32/37、步长 1。复用历史固定决策的原始重训练 Current，E85-M 的标记与载荷独立写出。CE3、B3 各两条三帧，CE32 为七条 C/E 各 32 帧。CE32dev 为先前五条开发位置。两片保留位置已用于 S2、S3 的历史检查。MarketPlace 10 位三帧单点与四点曲线分列。未纳入未齐的 RitualDance 以及正式全帧实验。

- [逐序列逐 QP](s8_points.csv) · [直接曲线](s8_curves.csv) · [均值](s8_means.csv) · [分组](s8_class.csv) · [单点替换](s8_qp.csv) · [替换均值](s8_qp_means.csv) · [分段](s8_pieces.csv) · [单点](market.csv)。逐点表含净位数、文件总位数、码率、逐分量 PSNR、Current 同点、M 的位数、源窗及哈希。共 396 个方法点、396 条配对曲线、1,584 个替换。分段时间按窗口内帧号从 0 计，两端包含。替换只换单一 QP，不可把四项相加。按项目 PCHIP 分量积分和 6:1:1 汇总，片名等权，正号表示回退。
- [原生编码复核](native.csv) · [逐窗解码与 Current 样本比对](s8_verification.csv) · [控制检查](gates8.csv) · [表项](table8.csv) · [S3 包独立构建记录](build_S3.csv)。reference 为原始 Current，offline 表示该表没有配对的本轮原生收据，rewritten_decoded 为独立重写后原生解码，native_exact 为原生编码完整文件吻合。复核表的 sec 是校验时读取的秒数，不参加性能统计。
- [三帧原始计时](pilot8/all.csv) · [逐点](pilot8/points.csv) · [汇总](pilot8/means.csv) · [32 帧原始计时](long8/all.csv) · [逐点](long8/points.csv) · [汇总](long8/means.csv)。每批 144 条，解码程序为普通 DecoderApp。计时与幅值拟合、编译和原生编码隔离。
- 开发对照分为 [S4 累积误差](score/score_means.csv)、[S5 配准](warp/warp_means.csv)、[S6 区域标记](tree/tree_means.csv)、[S7 幅值](frequency/frequency_means.csv)、[S8 联合](union/union_means.csv)。各目录的 points、curves、qp 和 means 后缀分别给出逐点、直接曲线、单点替换与片名均值。使用临时标记计入净位数，不是原生模式的交付标记。S5、S6 高档在对应消融中直接与 S3-9 配对。S8 的各预算统一与 S3-8 比较。不同组不得相加。
- [S5 开发观测](diagnostic/compare5_main.csv) · [S6 开发观测](diagnostic/compare6_main.csv) · [幅值风险集](diagnostic/risk.csv) · [分语法价格](diagnostic/prices.csv)。价格按各自动态区间分段统计，对 M 的节省为正。归属随上下文顺序变化，未把它解释成可加的净码流收益。
