# E9.16　独立构建、模型选择与回退

## 一　环境和身份

本阶段将同轮重训练 Current 解码 CPU 时间设为 100%，解码开销允许上限为 108%。不改变原始重训练基准、编码配置、内容范围及 BD-rate 口径。只做短窗验证。

冻结的完整构建输入在独立工作树 `runs/atg_e9_20261217/versions/S16/HHI`。本地完整包 `E9-S16-HHI.zip`，仅源文件包 `E9-S16-source-only.zip`。解压到新目录，进入 HHI。执行 `sha256sum -c --quiet PACKAGE-SHA256SUMS` 和 `sha256sum -c --quiet E9-SHA256SUMS`。后者包含 1,377 个输入，清单的 SHA-256 为 `4957745c0558893900602effc26d57dd6fbad51ca46f498a5af93750317efd7a`。

Linux x86-64，GCC 11.4，CMake 3.22，Release，AVX2 和 GNU Make。执行 `make -j`。需要限制并行编译可显式设置 HHI_JOBS。使用 `python3 scripts/atg_e9/verify_s16.py` 做只读核验，配合另行解压在 HHI 上级目录的本地短码流包可核对各条码流。用 `python3 scripts/atg_e9/check_law16.py source/Lib/CommonLib/Atg9Score.h` 运行独立整数与数学检查。

`source/Lib/CommonLib/Atg85Config.h` 控制 `JVET_BJUT_ATG_E9`。为保留旧行为默认值为 18，不指定模式继续选择 S10-18。设为 0 时关闭 E9，先前工具继续服从各自的宏。各次运行先清空旧 HHI_ATG 环境，只设下面一个变量。单独设 `HHI_ATG_E9=0` 恢复不写实验标记的 Current 路径。速度对照一律使用独立重训练程序。

## 二　短窗方法表

|编号|方法|独立程序及编码端环境|mode|SPS|
|---|---|---|---:|---|
|0|Current|原始重训练参考|原版|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S13-22|S13R1，HHI_ATG_E9=22|33|0xe926|
|3|S14-26|S14，HHI_ATG_E9=26|37|0xe92a|
|4|S14-28|S14，HHI_ATG_E9=28|39|0xe92c|
|5|S14-30|S14，HHI_ATG_E9=30|41|0xe92e|
|6|S16-31|S16，HHI_ATG_E9=31|42|0xe92f|
|7|S16-32|S16，HHI_ATG_E9=32|43|0xe930|
|8|S16-33|S16，HHI_ATG_E9=33|44|0xe931|
|9|S16-34|S16，HHI_ATG_E9=34|45|0xe932|
|10|S16-35|S16，HHI_ATG_E9=35|46|0xe933|

S16 编码日志核对 `compiled=18 revision=S16` 及 mode。解码器从 SPS 读取编号，不设编码环境强行改变解码路径。旧版遇到未支持编号应拒绝。研究标记只用于配套软件。权重已内置，解码时不加载训练数据。

[数学报告](24_drift.md) · [算法和证据](25_score.md) · [明细索引](../results/atg_e9_20261217/part10/README.md)

## 三　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md 只做短窗预检。
1. 轮次与源码　test_ATG_E916_short，HHI_TS_pred，codex/atg-e9-lab 文档分支。本地 E9-S16-HHI.zip，另备独立重训练 Current、CP3、S13R1 和 S14。见 docs/experiments/atg_e9/26_build.md。
2. 方法与顺序　按 26_build.md 第二节编号 0 至 10，清空旧环境，每法单独核对程序和模式，使用配套解码器。
3. 对照与通道　原始重训练 Current 对应 retrained_cabac_anchor_20261211 和 LBeu1，候选 LBeu2。保持同构建、输入和工具条件，分开直接比较 Current、E85-M、S14-26、S14-28 和 S14-30。
4. 测试矩阵　LB_HIGH，NumSignPred=4，步长 1，QP22/27/32/37。RaceHorsesC 起始 160 连续 3 帧，FourPeople 起始 448 连续 3 帧，RitualDance 起始 256 连续 8 帧。每方法 12 点，共 132 个模拟点，片名及长度分组。
5. 程序与产物　EncoderApp、DecoderApp，构建 DecoderAnalyserApp。关闭额外公共优化。保留命令、程序和输入摘要、净位数和全文件长度、Y/U/V PSNR、逐帧哈希、编解码 CPU 秒。
6. 写表与回传　按组保存计划、身份和逐点状态，各分量分别积分后按 6:1:1 加权。不补无效点。解码按同轮同核 Current 为 100%，允许上限 108%，高负荷点单列。
7. 本轮验收　仅离线构建及模拟调度，回复入口、最小复制清单、结果位置和预检状态。不提交正式作业，不运行全帧测试。
```
