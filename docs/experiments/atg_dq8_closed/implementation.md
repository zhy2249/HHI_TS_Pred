# DQ8-R1 的实现和复现

## 决策变化从哪里来

依赖量化（DQ）把到达同一状态的路径压缩为一条。若两个前缀对任意共同后缀的真实费用之差恒定，且其优劣顺序与网格中的近似代价一致，这次合并才足以保证局部最优。原程序的状态可以决定后续反量化格点，但没有记录完整的系数邻域、符号预测、像素取整、裁剪和双边滤波结果。因此同一状态下，网格前缀代价的排序在真实评估时可能变化。先导实验证明存在这种翻转，见[路径保留分析](../atg_dq_retention/README.md)。

本轮把复查放到编码器实际比较变换及残差方案的位置。每次都保留原路径，避免仅凭近似排序强制改用另一个量化结果。

1. 在四状态 DQ 做原始搜索时，记录实际出现的入边和网格累计代价。推断为非零的位置不添加虚构零边。跳过一组时把占位节点排除在可替换的合并点外。
2. 原始非零路径若合法，先恢复其余可达且合法的终态路径，原路径与这些路径合计至多 4 条。
3. 当原路径至少有 8 个非零系数时，沿可达终态回溯。对列 j 的一条真实失选入边 e，用该边替换原先的入边，其余部分从原网格恢复。末列和中途合用 8 个名额。按下式由小到大保留合法候选，同价时先按扫描列、入边次序和终态编号确定顺序。

\[
s(e,t)=[C(t)-C(t_0)]+[C_j(e)-C_j(e^*)].
\]

第一项为终态与原始终态的代价差，第二项为同一目的状态内替换入边的差。两项都用原 DQ 网格的整数单位。这个量只用于筛选。改动后缀上下文或实际失真时，它不保证等于真实代价差。

4. 从同一入口逐一重算候选。帧内重置 CABAC 估计器、编码单元上下文和变换搜索门限，帧间沿用原评估器的上下文恢复及零残差比较。重新运行反量化、逆变换、符号处理、原工具条件下的双边滤波和失真计算。以原程序对应的像素域失真和分数比特代价比较。只接受严格更小的代价。若最后一次试算的候选未胜出，重演赢家并断言代价相同。
5. 把赢家交回原模式搜索。后续模式、划分、环路滤波及参考预测可以改变。对给定候选集合的局部改进没有整段码率或 BD-rate 单调性的保证。最终评价取各自完整闭环的码流和重建质量。

## 边界与实现

- 仅对亮度、宽高均在 4 到 32 内、启用延迟符号处理的四状态 DQ 生效。跳过变换、显式缩放列表、符号隐藏和全零原解等不进入扩展复查。保留适用的 MTS 和非分离变换合法性约束。
- 每次访问最多额外评估 3 条其他终态和 8 条单次替换路径。提交赢家可能再算一次。每列最多 18 条原始边，最多 1024 列，量化器按需分配候选缓冲。没有展开全网格的多路径动态规划，也没有对多次联合替换求全局最优。
- 编码器末尾的 `DQ8_SEARCH` 按搜索访问累计。包括未成为最终模式的试算，不能解释成最终码流的 TU 覆盖率。end_wins 与 edit_wins 按本次评估的最终赢家互斥计数。
- 不改变解码规则、语法、量化格点、CABAC 表和解码器状态。原解码器读取的是各方案自己实际生成的码流。成功解码必须逐帧验证嵌入的 MD5，并比较同一方案的编码重建与独立解码输出。两个方案彼此不要求重建相同。

| 入口 | 职责 |
|---|---|
| `source/Lib/CommonLib/TypeDef.h`、`source/App/EncoderApp/encmain.cpp` | 控制宏与启动标识 |
| `source/Lib/CommonLib/DepQuant.cpp`、`DepQuant.h` | 真实入边、终态回溯、合法性过滤、候选池访问 |
| `source/Lib/CommonLib/Dq8Retention.h` | 量化字恢复、复查、赢家提交与计数 |
| `source/Lib/EncoderLib/IntraSearch.cpp`、`IntraSearch.h`、`InterSearch.cpp` | 原帧内和帧间代价函数接入 |

[源码差异指纹](../results/atg_dq8_closed/changes.csv)另含构建生成的 version.h。完整包内含 source、cfg 和构建依赖。

## 构建与回退

解压 DQ8-R1-HHI.zip，进入 HHI 目录运行 `make -j`。本机设 `HHI_JOBS=6` 控制编译并发，Release、GCC 11.4、关闭 LTO。版本宏统一在 `source/Lib/CommonLib/TypeDef.h`。保持 `CABAC_RETRAINED_INIT=1`、TS 固定预测器使用 Current，`JVET_BJUT_DQ8=1` 为默认候选，启动行含 `EXPERIMENT: DQ8-R1`。原版回退在另一份干净副本中置 0 并重新编译。实测对照使用独立的原始重训练 Current，源码树为 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`。

下例在空的工作目录中运行。HHI 是编译后的候选工程根目录，CURRENT 是原程序根目录，VIDEO 是素材所在目录。其它 QP 更换 -q，Johnny 使用对应序列配置和输入。RA 把首个配置换为 encoder_randomaccess_nx2High.cfg 并指定 33 帧。

```bash
"$HHI/bin/release/EncoderApp" \
  -c "$HHI/cfg/encoder_lowdelay_nx2High.cfg" \
  -c "$HHI/cfg/per-sequence/BasketballDrill.cfg" \
  -i "$VIDEO/BasketballDrill_832x480_50.yuv" \
  -fs 64 -f 32 -q 22 --TemporalSubsampleRatio=1 \
  --PrintHexPSNR=1 --SEIDecodedPictureHash=1 -b stream.bin -o rec.yuv >enc.log 2>&1
"$CURRENT/bin/release/DecoderApp" -b stream.bin -o dec.yuv --OutputBitDepth=10 >dec.log 2>&1
cmp rec.yuv dec.yuv
```

参考点在单独目录使用相同参数，仅将编码器换为 Current。每个配置、片名、方法和 QP 独立编码，不把多个片段的重置状态拼成一条曲线。
