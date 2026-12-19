# D1 搜索与 TQ2-Z1 数值存档

2026-12-19。[研究报告](../../atg_tq2_search/README.md)。保留既有 D1 与 H8 档案。该处没有将其他技术的收益记入 Z1。

| 文件 | 范围与口径 |
|---|---|
| [可分代价](exact.csv) · [输入](cases.csv) | 八段中面积至多 64 的 7,470 块。old_loss 是根据旧解选字、按 D1 复算与直接联合优化的差，单位为模型等价 bit，正值表示改善 |
| [局部真实候选](shadow.csv) · [汇总](shadow_summary.csv) | 11,939 块。bits_saved 正值为节码，sse_decrease 正值为误差下降。actual_gain 是局部代价差，不是实际输出比特 |
| [对称类](mask.csv) · [按奇偶分布](patterns.csv) · [嵌套投影](nested.csv) | 全部 16 个掩码，12 个原样本点，160 个合成例 |
| [理想变换](nonlinear.csv) · [尺度控制](band_tests.csv) · [合计](band_means.csv) · [半径](radii.csv) | 浮点辅助 DCT 及末端取整，非像素误差。opt 需要编码端真值，未用于解码 |
| [局部像素误差](effects.csv) · [各控制汇总](gains.csv) | 18 个存档点 45,271 个符合条件的亮度块，SSE 的负变化代表改善。incoming 是最终 Z1，其他方法仅作消融。dev、previous、additional 以第 7 节清单为准 |
| [原生单点](native.csv) · [逐帧](frames.csv) · [独立解码校验](dec_check.csv) | 重训练 Current、LB_HIGH、QP37。两片各三帧，含实际 Y/U/V PSNR、码量和文件摘要。没有四点曲线，不记 BD-rate |
| [工程变动](source.csv) | 仅列相对 Current 的八个变动文件和指纹，工程独立交付 |

D1 局部候选方法名中，old 为原始四个终态加原解，common 为只估共同偏移，neutral 为假设角色均值零，estimated 使用原路径角色均值，extremes 使用两个端点，three 为两端与零值，union 汇集全部近似候选。每项均保留原候选池。汇总时分开按段等权和合并比特，禁止与帧级真实码率混用。

工程 ZIP 的 SHA-256 为 854880f38d0aa021a6c5380192bf9976e42f3b98e57c88f0929c4732d2070bf4，源码包为 3e51659954f18e400946fb358e4cdbb5b78eb21dfc0b892cb54aea766431dac3。
