# E9.13　末位置几何、幅值和风险集

[推导与反例](../../../atg_e9/17_risk.md) · [算法与实测](../../../atg_e9/18_spectrum.md) · [运行和回退](../../../atg_e9/19_build.md) · [实际身份](catalog.json) · [原参数冻结](freeze13.json) · [初版故障与修订](repair.json)

2026-12-17。选择依据不含本轮 hold、extra、unseen32、freshB 及 MarketPlace 结果。片名和部分位置在早期版本已知，不能把跨版本比较当成完全盲测。LB_HIGH，步长 1，QP22、27、32、37，NumSignPred=4。模式 high、high_intra、lite、full 分别为 S13-22、23、24、25，实际程序为 S13R1。初版有同步问题，不能用于运行。

|分组|输入|用途|
|---|---|---|
|CE3|RaceHorsesC 224、FourPeople 512，各三帧|开发|
|B3|BasketballDrive 192、Cactus 96，各三帧|开发|
|CE32|七条 C/E，各 32 帧|五片开发，两片历史保留，实际位置见逐点表|
|CE3alt|RaceHorsesC 160、FourPeople 448，各三帧|同片名不同位置核验|
|C32alt|RaceHorsesC 128，32 帧|同片名不同位置核验|
|B8|RitualDance 256，八帧|先前 S10 的独立片名，本轮复用|
|market|MarketPlace 160，三帧 QP37|只有单点|

- [逐点](s13_points.csv) · [直接曲线](s13_curves.csv) · [分组平均](s13_means.csv) · [类别](s13_class.csv) · [单点替换](s13_qp.csv) · [单点](s13_market.csv)。15 个四点位置，含 Current、E85-M、三个直接父版本和四个候选。540 个方法点、405 条直接曲线、1,620 个单点替换。净位数按 HHI 口径排除哈希 SEI，文件总位数另列。逐分量 PCHIP 对数码率积分，6:1:1 后片名等权。单点替换保留另外三个参考点，仅作分解诊断，不能直接求和。native_current 指历史 Current 从原始视频编码，integer 为离线整数写出，replayed_decoded 为重写后原生解码，native_exact 为从原视频重新编码并与重写逐字节一致。
- [分段](s13_pieces.csv) · [逐帧和触发条件](s13_events.csv) · [开发组调用量](usage.csv)。帧号从零开始。bits 与 ref_bits 使用完整 HHI 口径，raw_before 和 raw_after 仅为熵子流载荷。unchanged_trailing 逐帧比较首帧以后的载荷。对比只在相同父版本上进行。
- [原生编码点](native.csv) · [逐窗解码](checks.csv) · [控制测试](gates.csv) · [导出函数核验](check13.csv) · [表大小](table13.csv)。checks 含新增对照的 36 行及 S13 的 244 行。每档 61 个窗口、1,131 帧验证，非独立样本。收据里的 sec 不作独立性能结论。
- [拟合组门限计数](law/observed.csv) · [有理数校验和合并代价](law/summary.json) · [逼近下界的构造](law/tight.csv)。
- 开发消融按[基本特征](generic/generic_means.csv)、[尺度和占用](geometry/geometry_means.csv)、[条件选择](selective/selective_means.csv)分组，各自还有 points、curves 和 qp 表。使用临时标记计入长度，不当作原生交付模式。第一版日志换行问题修复后对全部 396 个基本特征方法点核对流摘要，均相同。
- [三帧](pilot13/means.csv) · [32 帧](long13/means.csv) · [B 八帧](ritual13/means.csv)。各组 all.csv 含 144 项执行记录，points.csv 含六轮 CPU 中位数和极值。各自独立以同批 Current 为分母，不能跨批相减。

- [等价比较](integer/means.csv) · [逐次计时](integer/all.csv) · [四个位置](integer/points.csv) · [实现身份](integer/identity.json) · [替换记录](integer/changes.csv) · [核验凭据](integer/proofs.csv)。该目录记录额外同顺序链接试验，使用原 S13 码流。

本阶段仅进行短窗研究，不启动正式全帧。
