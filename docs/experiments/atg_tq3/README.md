# TQ3　率失真几何与可恢复的量化表示

2026-12-19 · [十三节目标原文](../../external_inputs/TQ3.md) · [实测与复算数据](../results/atg_tq3/README.md) · [上一阶段](../atg_tq2_search/README.md)

**阶段结论**　TQ3-R2 改变量化字代表的重建点。亮度帧间残差入口的 967 个块中，四个开发窗口在固定标签、固定入口下均有小幅正改善。计入实际搜索失真后，每段仅节省约 28 至 57 等效 bit，新 SPS 每段多 24 bit。原生四个三帧点中有一个点同时降低码率并改善全部分量。尚不能证明稳定的等质量收益。−0.50% 仍是长期目标。

| 主题 | 章节 |
|---|---|
| 信息的可恢复性 | [共同答案](01_problem.md) · [方向价格](02_direction.md) · [DQ 终态](03_phase.md) |
| 数学构造 | [曲率与步长](04_geometry.md) · [格点分离](05_index.md) · [双端规则](06_execution.md) |
| 量化与搜索 | [真实乘子和代价](07_local.md) · [选择与归因](08_rule.md) · [改选判据](09_selection.md) |
| 验证与边界 | [闭环](10_native.md) · [整数例子与失败版](11_checks.md) · [成本与工程](12_cost.md) · [结论和相关研究](13_conclusion.md) |

## 复现

本次文档分支 codex/atg-tq3 的源码保留重训练 Current，基准 source 树为 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。实验代码单独交付。源码包 TQ3-R2-source.zip 共 373 个文件，根目录为 source。TQ3-R2-HHI.zip 提供带配置、模型和构建系统的工程。两包内源码指纹相同。[十处源码变动清单](../results/atg_tq3/source.csv)。

解压完整包进入 HHI 目录，执行下列命令。示例以环境中的 8 位 4:2:0 原视频为输入，替换 INPUT 后使用。程序身份为 TQ3-R2，期望编码和解码日志分别含 TQ3-R2 encoder SPS D3A2 与 TQ3-R2 decoder SPS D3A2。保留 CABAC_RETRAINED_INIT=1。宏设 0 后在独立目录重编恢复 Current。实验标识位于私有 SPS 扩展 7，不主张与外部标准解码器互通。

~~~bash
make -j
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg \
  -c cfg/per-sequence/RaceHorsesC.cfg -i "$INPUT" -fs 160 -f 3 -q 37 \
  --TemporalSubsampleRatio=1 --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  -b R2.bin -o R2-enc.yuv
bin/release/DecoderApp -b R2.bin -o R2-dec.yuv --OutputBitDepth=10
cmp R2-enc.yuv R2-dec.yuv
~~~

验证资料包内的 recheck.py 可离线复核局部、重排、闭环和计时表。原始 YUV 不随包提供。TQ3-R1 为已排除的失败实现，禁止用它代替候选。历史档案未作改写。

## 给脚本窗口的实验需求

1. 轮次与源码　TQ3_R2，随本轮交付 TQ3-R2-HHI.zip，设计见本文及第 6 节。
2. 方法与顺序　Current 取 JVET_BJUT_TQ3_R2=0，R2 取 1，后者 SPS 0xD3A2。分开构建。
3. 对照与通道　重训练 Current，LB_HIGH，DepQuant 1、NumSignPred 4、时间采样步长 1。
4. 测试矩阵　RaceHorsesC 起点 160，FourPeople 起点 448，各三帧 QP27、37。均已在本地完成。
5. 程序与产物　EncoderApp、DecoderApp、DecoderAnalyserApp。保留实际码量、逐分量 PSNR、各帧 MD5 和重建校验。
6. 写表与回传　按本轮独立短窗目录登记，不补点，不计算或汇入正式 BD-rate。
7. 本轮验收　无需新增运行脚本或提交。未授权正式全帧或服务器批量测试。
