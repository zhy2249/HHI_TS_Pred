# E9　独立片名、信令与复核

[独立八帧组](../../../atg_e9/15_ritual.md) · [主动表示](../../../atg_e9/14_signalling.md) · [实现审查及脚本交接](../../../atg_e9/16_review.md) · [程序身份](catalog.json) · [独立构建 S10](build_S10.csv)

2026-12-17。所有短窗都以完整重训练 Current 和原有配置为参照。Class B 的 RitualDance 从 256 开始连续八帧，步长 1，QP22/27/32/37。原始 Current 从 YUV 编码。其它模式的实际算术流使用同一决策和重建，分别原生解码。无完整十二片名全帧结论。

- [源片段](B8/segment.json) · [Current 逐点收据](B8/ritual_catalog.csv) · [二十种程序与模式逐点](B8/ritual_points.csv) · [直接比较](B8/ritual_curves.csv) · [单序列分量](B8/ritual_means.csv) · [四个替换点](B8/ritual_qp.csv)。各方法对每个指定参考独立积分，从同片段同 QP 比较。替换不是可加贡献。净位数排除哈希 SEI，文件总长度另存。
- [分段](B8/ritual_pieces.csv) · [总位数汇总](B8/net_bits.csv) · [逐代解码](B8/ritual_decoded.csv) · [统一解码器](B8/single_decoder.csv)。逐代解码器收据含 76 个候选点，统一解码器另读包括 Current 的 80 份文件。sec 为校验记录，同核结果另列。
- [原始质量](B8/prefix_original.csv) · [同一流前缀逐点](B8/prefix_points.csv) · [前缀曲线](B8/prefix_curves.csv) · [替换](B8/prefix_qp.csv)。1 至 8 帧有重叠，均重新计算码率与三个分量的平均质量，各前缀不独立。[其它配置及补充单点](alternate.csv) 单列。
- [B8 计时](ritual10/all.csv) · [逐点](ritual10/points.csv) · [各轮](ritual10/rounds.csv) · [汇总](ritual10/means.csv)。[等价路径检查](speed/decoder.csv) · [同核计时](long12/all.csv) · [逐点](long12/points.csv) · [各轮](long12/rounds.csv) · [汇总](long12/means.csv)。两组均各有 144 条，不能直接套用一组的 Current 秒数到另一组。
- [主动修正逐点](side/act_points.csv) · [直接比较](side/act_curves.csv) · [替换](side/act_qp.csv) · [含前缀代价汇总](side/act_means.csv) · [逐帧回读](side/reads.csv)。表内 hhi_saving 为对 S10-18 的净位数差，和每行 reference 指定的 BD-rate 参照分开。只计固定轨迹的算术读写，未集成原生解码。
