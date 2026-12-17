# E9.10　源码、运行控制与脚本交接

## 一　编译和恢复基准

独立构建输入存于隔离工作树 `runs/atg_e9_20261217/versions/S10/HHI`。完整包 `E9-S10-HHI.zip`，仅源码包 `E9-S10-source-only.zip`。构建清单 1,372 项，摘要 `296722b5f1713cf015d19c5814c85a6288d00918f8a02aae491668b65c08cae9`。解压至新目录，进入 HHI，执行 `sha256sum -c --quiet E9-SHA256SUMS` 后运行 `make -j`。本机为 Linux x86-64、GCC 11.4、Release、AVX2、LTO 关闭。无需训练记录。包内保留普通及分析器构建。

`source/Lib/CommonLib/Atg85Config.h` 的 `JVET_BJUT_ATG_E9` 默认 18，设为 0 后不识别 E9 实验流。运行前清除 HHI_ATG 各版本环境变量，再仅设置所选一项。仅设 `HHI_ATG_E9=0` 恢复无 E9 标记路径，确认 mode 为 0。速度基线用独立重训练程序。关闭额外公共提速。解码端使用 SPS 标记选择固定表，未识别标记须拒绝。

## 二　方法表

|编号|方法|程序与环境|mode|SPS|
|---|---|---|---:|---|
|0|Current|独立重训练参考|原版|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|3|S9-14|S9，HHI_ATG_E9=14|25|0xe91e|
|4|S10-18|S10，HHI_ATG_E9=18|29|0xe922|
|5|S10-19|S10，HHI_ATG_E9=19|30|0xe923|
|6|S10-20|S10，HHI_ATG_E9=20|31|0xe924|
|7|S10-21|S10，HHI_ATG_E9=21|32|0xe925|

S10 编码器显示 `compiled=18 revision=S10` 加表列 mode。新解码器按标记显示对应 profile。旧版本预期为 `revision=S8`、`revision=S9` 或 `revision=CP3`。改变编译默认值时应同步核查启动信息。各模式的程序指纹、标记及复核记录见[数据目录](../results/atg_e9_20261217/part5/README.md)。

## 三　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md 实现本轮实验脚本。
1. 轮次与源码　test_ATG_E910_LB_BCE，HHI_TS_pred 的 codex/atg-e9-lab 文档分支，源码用本地 E9-S10-HHI.zip 及配套 S9、S8、CP3 和重训练 Current，按 docs/experiments/atg_e9/13_build.md 的两节表格及清单核验。
2. 方法与顺序　13_build.md 第二节的 0 至 7，独立构建，逐一验证启动行和解码 SPS。主比较为 4 至 7 对 0、1、2、3。
3. 对照与通道　重训练 Current 使用 retrained_cabac_anchor_20261211 记录的独立参考，所有方法同轮实测。Current 用 LBeu1，各候选用 LBeu2，核对两通道工具参数相同，以站点原生模板预检。
4. 测试矩阵　LB_HIGH，NumSignPred=4，QP22、27、32、37，起始 0 步长 1。B 为 MarketPlace 600、RitualDance 600、Cactus 500、BasketballDrive 500、BQTerrace 600。C 为 BasketballDrill 500、BQMall 600、PartyScene 500、RaceHorsesC 300。E 为 FourPeople、Johnny、KristenAndSara 各 600。每方法 48 点，八方法 384 点。
5. 程序与产物　EncoderApp、DecoderApp，分析器只核验可构建。关闭观察器与额外公共优化。记录程序及输入哈希、完整参数、HHI 位数及文件字节、逐帧 MD5、重建摘要、Y/U/V 质量与编解码 CPU 秒，保存失败日志。
6. 写表与回传　每组完成自动写表。回传 reports/、原生计划和身份、逐点质量与一致性表。对每个参考独立计算分量和 6:1:1，再对十二片名等权。缺失曲线不补。
7. 本轮验收　仅离线预检并模拟调度，不提交正式队列。请回复最小复制清单、无参数运行与汇总命令、输出位置和实际验证结果。
```
