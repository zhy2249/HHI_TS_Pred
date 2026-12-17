# E9.0　数据登记

[研究记录](../../../atg_e9/01_probe.md) · [身份与摘要](identity.json) · [轨迹清单](catalog.csv) · [Current 和 M 交叉解码](cross.csv) · [基线算术写出](replay.csv)

[逐序列逐 QP](points.csv) · [片名四点](curves.csv) · [范围均值](means.csv) · [单点替换](qp.csv) · [含开发样本的位数](bits.csv)。单位为 kbps、dB 和百分比。每个 QP 仅将该点替换为候选，其余三点均来自该列参考。每行原始 Current 位数与对应质量保留，未补点。按分量积分后 6:1:1 加权，范围内各片名等权。

main 和 classB 为各自两个片名的三帧主测，history 为 C/E 两片名的 32 帧组。stability 的 BQMall 不同 QP 来自不同位置，只登记单点位数。ft2 和 ftC 为离线诊断编号，均使用原始 Current 决策和质量，包含同长的实验标记，未在新解码器核验。没有本轮原生四点、正式全帧或正式复杂度数据。fit 和 transfer 作为拟合输入，不进入均值。catalog 内的 log 留空表示该条的编码日志未随轨迹使用。

[旁路名义价格](bypass.csv)、[重建时符号置信度](signs.csv) 和 [局部输出校正](pixels.csv) 为互相独立的筛查。site 来自观察器的调用位置。signs 的 saved 单位为名义比特。pixels 的数值是逐帧 PSNR 改变量，未扣发送参数成本，未写出为编码流。
