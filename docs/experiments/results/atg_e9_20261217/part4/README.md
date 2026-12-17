# E9.9　节点准入与有限区间价格

[模型与验证](../../../atg_e9/10_budget.md) · [构建和脚本交接](../../../atg_e9/11_build.md) · [身份](catalog.json) · [冻结记录](freeze.json)

LB_HIGH，QP22、27、32、37，步长 1。CE3 和 B3 各两条三帧，CE32 七条各 32 帧。独立列 MarketPlace 三帧 QP37。未包含尚在验证的 RitualDance 八帧组。未运行正式全帧实验。参考和训练范围与 S8 相同。S9-14 为 pressure，S9-15 为 early，S9-16 为 adaptive，S9-17 为 node64。

- [逐序列逐 QP](s9_points.csv) · [四点曲线](s9_curves.csv) · [分组均值](s9_means.csv) · [类别](s9_class.csv) · [单点替换](s9_qp.csv) · [替换均值](s9_qp_means.csv) · [分段](s9_pieces.csv) · [单点](market.csv)。共 440 个方法点、462 条直接曲线、1,848 个单点替换。逐点含净位数、文件总位数、总码率、质量、Current、M、哈希及来源。先对 Y/U/V 在各自公共区间积分，再取 6:1:1，按片名等权。替换值不相加。分段从 0 计，两端包含。reference 为 Current，offline 无本表配对收据，rewritten_decoded 为重放后原生解码，native_exact 为原生编码完整字节吻合。
- [逐位预算消融](budget/budget_means.csv) · [费用计数](budget/charges.csv) · [逐节点消融](node/node_means.csv) · [按窗口核验](node/checked.csv) · [访问类型](node/visits.csv)。子目录内的 points、curves、qp 按同一前缀列出全部开发结果。只在正式研究标记下检查新解码器。开发阶段预留组和 MarketPlace 仅用于核对计数，未加入开发 BD-rate。charged 是按名义表项上限记账，未使用的零散预算可能被舍弃。硬件和 CPU 时间须另测。
- [逐帧价格和原始子流](node/interval.csv) · [达到上界的构造](node/sharp.csv)。不含 SPS 和转义，负号表示候选更短。参照为 S8-12。
- [S9 原生编码](native.csv) · [逐窗解码](s9_verification.csv) · [S8 旧流复核](compat9.csv) · [模式检查](gates9.csv) · [上代独立构建](build_S8.csv)。
- [三帧解码](pilot9/all.csv) · [逐点](pilot9/points.csv) · [汇总](pilot9/means.csv) · [32 帧解码](long9/all.csv) · [逐点](long9/points.csv) · [汇总](long9/means.csv)。各 144 项 CPU 计时，核验收据的 sec 不用作计时。D 类两帧仅作[编码开销检查](encode/all.csv)与[汇总](encode/means.csv)。
