# TQ6-PD　只读诊断和代理代价

[研究报告](../../atg_tq6_pd/README.md) · [输入、模式与恢复指纹](catalog.csv) · [LB 范围](scope.csv) · [RA 范围](ra_scope.csv)

原重训练 Current。LB_HIGH 有六条三帧码流、两条 32 帧码流，另有 RA_HIGH 一条 33 帧码流。共 9 个既有点、115 帧，时间步长 1，输入 8 位、输出 10 位。包含原参数集、排除前后缀 SEI。所有原码流全帧 MD5 及 YUV 摘要通过。三帧窗口使用 QP27、37 或 32，较长窗口仅 QP32。未编码候选，无新码率、PSNR、四点 BD-rate、单 QP 替换或时间结果。台账不混入正式曲线。

| 窗口 | 起点 | 原码量 bit | 适用 TU | 触发 | 代理节省 % | 相位对照 % |
|---|---:|---:|---:|---:|---:|---:|
| LB KristenAndSara 32 帧 | 448 | 212808 | 672 | 38 | 0.02056 | 0.00475 |
| LB PartyScene 32 帧 | 320 | 586424 | 2386 | 183 | 0.04333 | 0.02525 |
| RA PartyScene 33 帧 | 96 | 1049336 | 4896 | 257 | 0.02424 | 0.01602 |

- [格点复核](grid.csv) · [原选可分离基型](basis.csv) · [单轴旋转机会](circle.csv) · [显式角度组内静态分布界](bounds.csv) · [跨片先验](prior.csv)。
- [符号与幅值](sign_cv.csv) · [第一个非零级](quant.csv)。I 限首帧，P 为帧间，包含 B 图像上的帧间块。
- [全绑定](matched_summary.csv) · [终类读出](readout.csv) · [窗口明细](audit.csv) · [逐帧贡献](detail_frames.csv) · [定价敏感性](stability.csv)。static 为 111 触发，dense 为八类逐一绑定，ideal 为有限二分法同窗最优，train 为跨片选择。使用原选基型、原反量化中心、量化字可重选的前缀价格，正值为等效节省。完整含义与边界见主报告第 8 至 12 节。
