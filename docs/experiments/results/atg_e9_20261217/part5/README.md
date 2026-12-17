# E9.10　按前缀选择观测范围

[报告及限制](../../../atg_e9/12_stencil.md) · [方法控制与交接](../../../atg_e9/13_build.md) · [程序身份](catalog.json) · [冻结记录](freeze.json)

LB_HIGH、QP22/27/32/37、步长 1。S10-18、19、20、21 在表中依次用 s10_pair、s10_range、s10_pairLite、s10_metadata。CE3 和 B3 各两条三帧。CE32 七条各 32 帧。另列 MarketPlace 三帧 QP37。没有正式全帧或未齐的 RitualDance 独立点。

- [逐序列逐 QP](s10_points.csv) · [直接曲线](s10_curves.csv) · [均值](s10_means.csv) · [类别](s10_class.csv) · [单点替换](s10_qp.csv) · [替换均值](s10_qp_means.csv) · [分段](s10_pieces.csv) · [单点](market.csv)。440 个方法点、495 条直接曲线、1,980 个单点替换。净位数按 HHI 排除画面哈希 SEI，文件总位数另列。原始重训练 Current 的质量及码率随行给出。PCHIP 在每个分量的公共质量区间分别积分，6:1:1 后按片名等权。单点替换仅用于解释影响，不能求和。分段从 0 计、首尾均包含。
- [标签与高档的分配方式](coarse/coarse_means.csv) · [计数](coarse/usage.csv) · [参考采样对照](stencil/stencil_means.csv) · [计数](stencil/usage.csv)。同目录 points、curves、qp 均保留。消融表中 charged 是名义查表上限，不能替代实际 CPU 时间。每个开发对照只用早期四组窗口计价。保留组只登记固定选择后的计数和结果。
- [实际字段](fields.csv) · [表项和大小](table10.csv) · [模式检查](gates10.csv) · [原生编码](native.csv) · [逐窗解码](s10_verification.csv) · [S9 独立构建](build_S9.csv)。reference 为原始 Current，offline 为该表未附配对回执，rewritten_decoded 为固定路径重写后原生解码，native_exact 为独立编码逐字节匹配。
- [三帧同核记录](pilot10/all.csv) · [逐点](pilot10/points.csv) · [汇总](pilot10/means.csv) · [32 帧同核记录](long10/all.csv) · [逐点](long10/points.csv) · [汇总](long10/means.csv)。各 144 份，单次验证过程的 sec 不进入同核结论。
