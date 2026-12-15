# ATG E8.1　2026-12-15 短窗记录

[研究说明](../../atg_e81/README.md) · [冻结范围](catalog.json) · [复核程序和开关](../../atg_e81/05_reproduction.md)

LB_HIGH，QP 22、27、32、37，两个样本分别取自 C 与 E。帧起点为输入跳过帧数。各方法点数齐全，没有补点。码率单位 kbps，PSNR 为 dB，BD-rate 为 %。每个参考独立积分，两个片名等权。固定路径结果不计为独立原生编码。

|集合|范围|逐点|逐序列|两条汇总|
|---|---|---|---|---|
|原生主对照|RaceHorsesC 160、FourPeople 448，3 帧，4 方法|[32 点](native_points.csv)|[曲线](native_curves.csv)|[分量](native_means.csv)|
|主对照重放|同一输入路径，另含 M|[40 行](main_points.csv)|[曲线](main_curves.csv)|[分量](main_means.csv)|
|历史路径重放|RaceHorsesC 32、FourPeople 96，32 帧，含 M|[40 行](archive_points.csv)|[曲线](archive_curves.csv)|[分量](archive_means.csv)|

模式 0 至 4 依次为 Current、E4.1、E8-P、E8.1 和 E8.1-M。模型短名为 current、e41、e8、selected 和 share。原生命令的来源字段相对于本地 `runs/atg_e81_20261215`。`mark_sha` 汇总逐帧编号、画面 QP、十六进制质量与三分量重建 MD5。`check` 记录文件和原生逆向状态。固定路径曲线的 `complete` 表示四点均有核验，数据类型以 `source`、`kind` 为准。

- [单点与分支版字节检查](pilot.csv) 包括两条新窗口 M 的 QP37 原生点及 RaceHorsesC QP37 五模式复测。单点不积分。[RA_HIGH](other_config.csv) 为 BQMall 起点 400 三帧 QP37。[D 类控制](smoke.csv) 为 BasketballPass 起点 96 两帧 QP37。
- [实际代价](costs.csv) 覆盖三帧、32 帧与既有八帧的标记流。[逐幅 VCL](pictures.csv) 的正号表示节省，不含 SPS。八帧集合与其它集合有共享前缀，分别记账。
- [特征与模型对照](banks.csv)、[语法组](groups.csv)、[按帧类型与语法组](groups_phase.csv)、[整数界](share_bound.csv) 保留拟合外的重放数值。
- [解码初测](decode_times.csv) 和 [中位数](decode_medians.csv)。[配对计时](paired_times.csv) 和 [配对中位数](paired_medians.csv)。[程序与配置](identities.json)。
- [逐 QP 单点替换](native_qp.csv) 只将目标 QP 换成实验方法，其余三点保留相应参考。每列仍进行四点积分，不是该 QP 上的直接码率比。
