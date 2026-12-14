# ATG-E3 数据索引与复算

2026-12-14 · [理论](../../ATG_E3_Observable_Theory_20261214.md) · [系统与研究判断](../../ATG_E3_Video_System_20261214.md)

## 数据入口

| 文件 | 用途 |
|---|---|
| [逐点表](rd_points.csv) | 420 条完整文件记录。源范围、工作点、总字节、总码率、分量 PSNR、SSE、CPU、概率和状态计数、输入与重建指纹 |
| [参考与实验配对](pairing.csv) | 700 条比较点，逐一列出参考和实验的 RD 元组、原始回执定位、冻结状态 |
| [逐序列 BD-rate](sequence_bdrate.csv) | 175 条有效四点曲线，分量公共质量区间、两种积分的偏差及 CPU 比 |
| [单 QP 诊断](qp_bdrate.csv) | 700 条，只替换目标工作点，其余三个仍用相应参考。697 条可计算，3 条非单调留空 |
| [分组统计](summary.csv) | 330 行。`qp=all` 为真正四点曲线的等权平均，其余为单点替换诊断。`scope` 逐项注明序列 |
| [有限路径模型对照](matched.csv) | 32 个 D 类完整工作点的新流与对应 `ffreeze` 的总字节、模型自信息、重建摘要 |
| [独立重建与像素核对](verified_pixels.csv) | 64 条主比较码流，30,400 帧次，优化读取器及独立 NumPy 分量指标 |
| [并发计时](cpu_concurrent.csv)及[批量结束后复测](cpu_repeat.csv) | 各 16 个单核整序列编解码结果。两轮次在同一次复测内顺序相反 |
| [HHI 窗口等价性](hhi_bo_aliases.csv)及[实际重编](hhi_bo_bitstreams.csv) | 10 条存量文件，235 帧，另一个系统。没有将其与 E3V1 曲线混合 |

### 冻结范围

| 阶段 | 来源及角色 | 覆盖 | 点数 |
|---|---|---|---:|
| discovery | V1，强制对齐及首批探索 | BasketballPass × 9 种 × 4 QP | 36 |
| revision | V2，严格合并、中心判据及对照 | D 四条分别有 6、8、7、7 种，按目录清单 | 112 |
| continuous | V3，整序列 AC32 显式双网格 | C 四条 × 4 QP | 16 |
| main | V3，逐帧载荷，预先指定 `fluma` 对 `apair` 和 `fpair` | D 四条 × 8 种，C 四条 × 6 种，各 4 QP | 224 |
| matched | 固定 `ffreeze` 的完整对象轨迹，32/40 位连续区间 | D 四条 × 2 种 × 4 QP | 32 |

同一条序列各阶段均按全帧范围编码。不同阶段的工作点不能拼成一条曲线。`pair` 整序列对照在 D 用 V2，在 C 用 V3 延续的同名逻辑。跨版本或转码对照不报直接 CPU 比值。`matched` 的字节数由独立编码产生，分量指标复用前已逐点比对重建 SHA256。其编码与解码 CPU 不混入常规模式决策计时。试验中没有补点。若程序测量项不适用，表列留空。

## 方法字典

- `single` 只有第一种预测。`explicit` 用两套原始网格和各自的最优支持端点。`private` 还用真实选中模式更新模型。`pair` 对每个网格的整条支持前沿及两种显式模式试算。`late` 把模式放到坐标之后。
- `aligned` 强制坐标共格，显式路径。`replay` 完全沿用其决策，只改表示。`quotient` 在共格对象上重新决策。`phase`、`soft`、`projected` 是形成双球判据前的硬切换、后验加权与完全加权对照。
- `collapse` 沿用 `pair` 的决定，只有重建完全相同才合并。`exact` 对同一约束重新搜索。`meet` 使用整数中心检验，`endpoint` 只搜索端点。非主方法的确切实现分别冻结在 V1、V2 源码中。
- 主矩阵以 `a` 表示直接边缘 AC32，以 `f` 表示异长路径整数码。`pair` 后缀要求显式区分，`meet` 后缀对所有分量应用中心规则，`luma` 后缀只对亮度应用该规则。`ffreeze` 将 `aluma` 的原决定交给异长码，`freplay` 对应 `ameet`。后两者是同重建对照，不是用来挑选结果的替代锚点。C 类冻结范围不含 `fmeet/freplay`。
- `marginal32/40` 为先重建与 F 后端相同的有限路径概率，再用连续码直接表示对象。文件魔数为 MX32、MX40，头和帧边界成本与 E3V1 一致。验证报告中的这两条曲线以 `ffreeze` 为参考，负号表示连续码更省。

## 口径和证据链

`rd_points.csv` 的每个点以 `phase,sequence,method,qp` 联合定位。`source_file` 为本地运行根下的回执文件，`source_sha256` 对应原回执。`input_sha256` 覆盖配置指定的有效 YUV 字节。`stream_sha256` 和 `recon_sha256` 是完整文件及全部重建像素的摘要。`verified` 必须为真。总率为文件字节数乘以 $8f/(1000n)$，$f$ 为每秒帧数，$n$ 为实际编码帧数。PSNR 逐帧按 Y、U、V 分别以 255 为峰值计算再平均。程序将单平面 SSE 的分母下限设为 1，主比较中没有触发。

`ideal` 是所选可观测对象的模型自信息，`alias_bits` 是该组相对最便宜单条同义描述的理想差。`local_bits` 是异长路径的有限模型自信息。`floor_cost`、`transfer_cost`、`priced_bits` 分别对应理论式 (16) 的两个误差和决策价格。`fractional_bits` 在 A 中为累计区间价格，在 F 中为净位移。`headers` 的单位是字节，`file_bits` 为含封装总位数。`shared`、`uneven`、`discarded`、`route1` 分别记录合并、长短不一、某条路径整容量为零以及实际选中第二条物理路径的块数。`accounting_bits` 是浮点分开累计的残差，`sum_round_allowance` 是逐点审计容差，不改变最终字节。

独立目录的 `analyze.py::catalog` 精确列出每一组身份和范围，调用项目 `ts_results_ledger.py::sequence_result/qp_result`，避免混入其他方法 CSV。正式 TS 的旧工作簿不适用于此新格式。每条 Y/U/V 曲线只在公共区间积分，6:1:1 在分量求解后计算。未通过的三条诊断均为 V1 `single` 对 `explicit` 的 QP22/27/32 混合曲线，不符合单调性，留空。主矩阵没有失效曲线。

## 复算入口

从工作区或本地增量包根目录运行。下面三条命令不读原始视频，分别检查派生表、构建并执行小规模验证、检查 Lean 整数证明。参考环境为 GCC 11.4、Linux x86-64、Python 3.10.12、NumPy 2.2.6 和 Lean 4.36.0。

```bash
python3 -B scripts/atg_e3/check_tables.py
python3 -B scripts/atg_e3/build.py --out runs/e3-repro --sanitize
ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0 lean scripts/atg_e3/Quotient.lean
```

完整重跑命令在本地包的 `scripts/atg_e3/README.md`。增量包内有数学证明、V1/V2 历史代码、冻结版 V3、独立匹配控制、等价优化脚本和汇总依赖。复现真实 HHI 子试验另需原源码和存量文件。原始视频、二进制输入输出、事件、原始回执与工作簿均未上传。
