# TQ3-R2 核验资料

[报告与交接](../../atg_tq3/README.md)。重训练 Current，LB_HIGH，亮度 10 位内部精度，符号预测 4，四状态 DQ。前三帧的起点和配置指纹见下表。候选程序的实验编号为 TQ3-R2，SPS D3A2。

| 文件 | 范围与单位 |
|---|---|
| [短窗点](RD.md) · [双端 RD](rd_points.csv) · [序列状态](sequence_status.csv) | 只登记 QP27 和 37。复用 ts_results_ledger.py 的缺点检查、Markdown 和 CSV 输出。22、32 无测点，无分量或加权 BD-rate |
| [实测](inter_native.csv) · [逐帧](frames.csv) · [输入](inputs.csv) | RaceHorsesC 160、FourPeople 448。均为三帧。实发 bit 不含 SEI，另列文件字节及区间原始视频 SHA-256。PSNR 以 dB 表示 |
| [CTU 变化](balance.csv) | dActual 为实发差，dEst 为最优结构估计差，dOther 为两者之差，dDeq 为失真换算，dBest 为 CTU 存储代价差除以 32768。dDBoffset 单列。norm 是实发差和局部失真换算相加后的相对节省，仅供诊断 |
| [相同入口](impact.csv) · [最差价格](selection.csv) · [作用子集](margins.csv) | 分母为各自完整短窗的 Current bit。正 Geq 为等效节省。R1 仅指强度 1/16 的局部动作，half 的 inter 行是 R2。interRoute 含 IBC。局部不计 SPS。分组有交叠，不相加 |
| [价格核验](price_audit.csv) · [旧路径复算](legacy.csv) | 量化调用、CTU、TU 和乘子比。旧 D1、Z1 仅两点的固定原始亮度诊断 |
| [方向](directions.csv) · [终态](phase.csv) · [映射](mapping.csv) | 全部为参考价格下的局部试验。位置费用未计条数。终态按 0 至 3 读取，0、1、2、3、4 分别指无偏移、正负四分之一步、正负半步 |
| [浮点筛查](proxy.csv) · [数学检查](bounds.csv) | 辅助 DCT 方向逐窗口拟合的乐观估计。linear 为一阶，另三种为梯度乘以一加归一化差分平方的 −1、−1/2、−2 次幂。scale 以像素域名义索引步长约四分之一计。合成验证使用确定种子 |
| [重排](rerank.csv) · [阈值](switch.csv) | 固定非零块、预测和变换，含重复候选。dR 为分数比特变化，rank 表示改选新增的等效 bit。阈值按价格插值 |
| [迁移](cross.csv) | transfer 为本轮未参与选择的历史 Current 固定路径。32 帧 PartyScene 320 与 KristenAndSara 448，各 QP27、37。只记受作用位置的滤波前亮度误差 |
| [构建](rebuild.csv) · [解码](dec_check.csv) · [排除记录](rejected.csv) · [变更](source.csv) | Current 和 R2 各四段。D3A1 的所有失败结果独立登记，不用于有效 RD 计算 |
| [计时原值](runtime.csv) · [点中位数](timepoints.csv) | 逻辑核 0 同核交替。repeat −1 为预热，cpu 与 wall 单位秒。输入和原生表相同 |

时间、码量、失真按各自窗口登记。四个开发点属于历史上已使用的序列和位置。没有正式全帧或服务器数据。
