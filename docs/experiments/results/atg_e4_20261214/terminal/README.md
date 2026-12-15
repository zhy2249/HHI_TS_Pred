# E4.2 终止编号明细

[返回主记录](../README.md) · [数学定义、对照与适用条件](../../../ATG_E42_Terminal_20261214.md)

使用与 E4.1 相同的 C/E 56 个输入。每条固定语法流搜索 16 个分区组合，核对原生熵写入器、解码事件和样本。BQMall 的独立四帧双编码仅作实现检查。此表为探索性对照，不能再计入主方案的样本数量。

|文件|内容|
|---|---|
|[points.csv](points.csv) · [flow.csv](flow.csv)|每个 QP 的两端 RD 数据、开销、选择编号分布和可用的帧级价格差|
|[curves.csv](curves.csv) · [means.csv](means.csv) · [average.csv](average.csv) · [single_qp.csv](single_qp.csv)|对 Current 的完整四点、分组、按位置和单点替换|
|[comparison.csv](comparison.csv) · [vs4_curves.csv](vs4_curves.csv) · [vs4_qp.csv](vs4_qp.csv)|各方向比较、直接相对 E4.1 的完整四点和单 QP|
|[prefix_cost.csv](prefix_cost.csv) · [prefix_curves.csv](prefix_curves.csv) · [totals.csv](totals.csv)|显式四位可逆前缀的价格对照、两种相对积分和总计|
|[按完成顺序](completion_order.csv)|首批 39 点、后完成 17 点及总计，均对同一批 E4.1 参考，不按视频重加权|
|[paired.json](paired.json)|原生 4 帧双编码回执、选中编号和完整流及重建指纹|
|[编码汇总](encode_timing.csv) · [组](encode_blocks.csv) · [逐次](encode_individual.csv)|2 个交替组，每组 4 次。编码每次 4 帧|
|[解码汇总](decode_timing.csv) · [组](decode_blocks.csv) · [逐次](decode_individual.csv)|30 个交替组，每组 4 次。解码每次 32 帧|

fixed 为 E4.1 对 Current。chosen 为 E4.2 对 Current。vs4 为 E4.2 对 E4.1。prefix_vs_current 是显式前缀的独立价格对照。terminal_vs_prefix 为末端表示相对前缀的直接积分。显式对照是可逆表示的计费比较，没有作为原生 HHI 应用的输出登记。
