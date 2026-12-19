# TQ4　变换量化结构创新与率失真优化

2026-12-20 · [确认的五节原文](../../external_inputs/TQ4.md) · [前一阶段](../atg_tq3/README.md) · [实验数据和复核入口](../results/atg_tq4/README.md)

**建议优先保留 U1。** 它直接改变变换系数重建集合，按照候选的解码可见信息分配规则，并为区域共享规则付费。四个开发窗口中，仅新格点的局部等效节省依次为 +0.0150%、−0.0305%、+0.0835%、+0.1273%。原生两点的码率和质量均有波动。尚无稳定等质量节码证据。

| 内容 | 章节 |
|---|---|
| 瓶颈、先验、首个原型 | [覆盖](01_evidence.md) · [激活区间](02_exposure.md) · [P1](03_p1.md) · [真实代价](04_cost.md) |
| 数学与算法 | [投影](05_tangent.md) · [U1 重建](06_rules.md) · [共同选择](07_selection.md) · [语法](08_packet.md) · [执行与算例](09_pipeline.md) |
| 验证与建议 | [归因](10_value.md) · [消融](11_ablation.md) · [原生](12_loop.md) · [复杂度](13_cost.md) · [技术判断](14_review.md) |

## 工程使用

两个版本分别以原始重训练 Current 为底座。文档分支保留 Current 源码，实验源码独立交付。原始 source 树为 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。完整包根目录 HHI，源码包根目录 source。不要把两个版本叠加到同一工程。用 GNU/Linux、GCC 11.4 和 CMake 3.22.1 验证。

| 版本 | TypeDef.h 控制宏 | 私有 SPS | 处理规则 |
|---|---|---|---|
| TQ4-P1 | JVET_BJUT_TQ4_P1 | D4A1 | 帧内 CTU 一个旁路位，首次合格量化调用选定 |
| TQ4-U1 | JVET_BJUT_TQ4_U1 | D4B1 | 图像区域树，编码器可读取先导计划，解码器只读码流 |

两版各自默认宏为 1。保留 CABAC_RETRAINED_INIT=1。关闭本版宏，使用独立构建目录重编以恢复 Current。官方对照取自独立 Current。回退测试重编受影响的翻译单元、链接基线未改库，在 128×128 单帧合成样本复现原码流和重建，并解码相应实验中的 Current。没有宣称所有通道验证完毕。

### 复现 U1 的 RaceHorsesC QP37

在完整包的 HHI 内操作。INPUT 指向该片 8 位 4:2:0 原文件。PLAN 指向研究包中 plans/lowdelay_RaceHorsesC_s160_f3_q37/tq4-u1.plan。选用独立空运行目录，避免混用文件。编码器读取其当前工作目录的同名计划，写入实际码流。无文件时内置的 111100001 是演示映射，不是该实测点的规则。单片单瓦片，正式的通用先导分析器仍待工程化。独立解码无需计划。

~~~bash
make -j
HHI="$PWD"
RUN=$(mktemp -d)
cp "$PLAN" "$RUN/tq4-u1.plan"
cd "$RUN"
"$HHI/bin/release/EncoderApp" -c "$HHI/cfg/encoder_lowdelay_nx2High.cfg" \
  -c "$HHI/cfg/per-sequence/RaceHorsesC.cfg" -i "$INPUT" -fs 160 -f 3 -q 37 \
  --TemporalSubsampleRatio=1 --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  -b U1.bin -o enc.yuv
mkdir independent
cd independent
"$HHI/bin/release/DecoderApp" -b ../U1.bin -o dec.yuv --OutputBitDepth=10
cmp ../enc.yuv dec.yuv
~~~

预期编码器报告 TQ4-U1、D4B1 和 supplied (12 bits)。FourPeople 对应起点 448、16 位计划。P1 相同配置下不需要计划，日志应显示 TQ4-P1 和 D4A1。两个实验版本均非标准互通码流。

### 分析器修复

初次解包后普通解码通过，分析器在与旁路语法相邻的统计路径崩溃。调试定位到 lfCccm 读取常规 bin 时引用已经失效的统计分类。现已明确指定新增位及该入口为 OTHER，调试统计改为保有值副本，防止局部对象销毁后被使用。修复只影响统计，普通编码算法、计划、码流标识和码流不变。重新打包后核对了变化文件，增量重编并对全部 24 帧用两种解码器独立复验。单独的 OTHER 计数不等于本实验新增位数。

## 给脚本窗口的实验需求

1. 轮次与源码　TQ4，独立 TQ4-U1-HHI.zip 和 TQ4-P1-HHI.zip，设计见本文。
2. 方法与顺序　重训练 Current、P1、U1 独立构建。宏值与版本标识见上表。
3. 对照与通道　LB_HIGH、DQ 1、NumSignPred 4、步长 1、内部 10 位。
4. 测试矩阵　P1 为 RaceHorsesC 160 与 FourPeople 448 各 QP27、37，BQMall 137 和 Johnny 333 各 QP32。U1 为前两片 QP37，各三帧，均已完成。
5. 程序与产物　普通编解码器和分析器。每点 U1 使用独立目录及对应先导文件。保留位数、PSNR、MD5 和重建指纹。
6. 写表与回传　仅登记短窗结果。缺点不补，不计算 BD-rate。
7. 本轮验收　已在本地完成。无新增脚本或排队任务，不开始正式全帧。
