# E9.3　冻结源码、独立复核与脚本交接

2026-12-17。本批提供两个研究模式，复核解码时间及其资源取舍。E9 目标仍按十二片名全帧计算。下文给出的正式矩阵只用于未来实验计划和脚本预检。

## 一　源码身份

以 E85-M 的 CP3 为起点。S2 的 `E9-SHA256SUMS` 有 1,368 项，摘要为 `4dbb9c4db92bfe6d08ada3cf163c981818dc4af45f258ca7c3010318e10d3fd8`。S3 有 1,369 项，摘要为 `03ddebae7bac656a0ec89037f5f4a09dac3fdaea1984007097b330a14a61b382`。各阶段源码分别保存在独立工作树 `runs/atg_e9_20261217/versions/{S2,S3}/HHI`。源码和码流仅本地交接。独立构建不需要学习框架、历史工作树、原始学习样本或外部下载。

在新的工作目录解压完整包，进入 HHI。先运行 `sha256sum -c --quiet E9-SHA256SUMS`，再运行 `make -j`。机器内存有限时可设置 `HHI_JOBS=3`。本地使用 x86-64、GCC 11.4、CMake 3.22、Release、AVX2，关闭 LTO 和额外公共提速。一次完整构建得到六个库和六个程序。全部算法的计时使用普通解码器。需用原始重训练 Current 和 CP3 独立对照程序复测，不能以同一可执行文件切换到关闭模式来替代速度参考。

S2 已从本地 ZIP 解压至全新目录，核验包内 SHA256 和构建清单，纯源码包的 source 与完整包相同。第一次构建中断后有 17 个残缺目标文件，增量链接失败。隔离整套中间产物，在已经校验的源目录重新构建，中途一次主机重启，检查目标文件格式并续编。最终全部目标通过。复算 239 条四点曲线、956 个单点替换和 336 条计时。另核查 225 份短码流哈希、文件长度、HHI 位数及 SPS。重新构建的程序对 MarketPlace 160、三帧、QP37 的 Current、M、S2 三档短流各解码一次，分析器另解 S2 中档，六份重建摘要相同。完整记录见[复核表](../results/atg_e9_20261217/part2/README.md)。

## 二　模式和运行

S3 控制头为 `source/Lib/CommonLib/Atg85Config.h`。`JVET_BJUT_ATG_E9` 默认 8。运行前清空 `HHI_ATG_E81`、`HHI_ATG_E82`、`HHI_ATG_E83`、`HHI_ATG_E84`、`HHI_ATG_E85`、`HHI_ATG_E9`。随后按下表只设置一项。E9 实验使用 SPS 扩展槽，解码器按流识别。采用 E9 新标记的码流需要支持该版本的解码器。未知标记必须拒绝。

|编号|运行名|运行选择|编码 mode|解码 E9 profile|标记|
|---|---|---|---:|---:|---|
|0|Current|重训练独立参考|原始版本|无|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|无|0xe855|
|2|S2-med|S2，HHI_ATG_E9=6|17|6|0xe916|
|3|S3-8|S3，HHI_ATG_E9=8|19|8|0xe918|
|4|S3-9|S3，HHI_ATG_E9=9|20|9|0xe919|

S3 的编码标识含 `compiled=8 revision=S3`。同一程序还支持先前七档。只设 `HHI_ATG_E9=0` 可退回无 E9 标记路径。关闭编译宏会关闭 E9 实验标记，早期模式仍服从各自的默认值，需显式检查 mode。E85-M 的独立解码器显示 `revision=CP3`、`common=off` 和 E8.5 profile 5。基准哈希、编译输入和 S3 开关测试另列。换机器或编译器时以输入清单和启动身份为依据重新建立程序哈希。

## 三　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md 实现本轮实验脚本。
1. 轮次与源码　test_ATG_E93_LB_BCE，HHI_TS_pred 的 codex/atg-e9-lab 文档分支，源码用本地 E9-S3-HHI.zip 及配套 S2、CP3 和重训练 Current，按 docs/experiments/atg_e9/05_build.md 的两节表格及清单核验。
2. 方法与顺序　上表 0 至 4，独立构建，逐一验证启动行和解码 SPS。主比较为 3、4 对 0、1、2。
3. 对照与通道　重训练 Current 使用 retrained_cabac_anchor_20261211 记录的独立参考，所有方法同轮实测。Current 用 LBeu1，各候选用 LBeu2，核对两通道工具参数相同，以站点原生模板预检。
4. 测试矩阵　LB_HIGH，NumSignPred=4，QP22、27、32、37，起始 0 步长 1。B 为 MarketPlace 600、RitualDance 600、Cactus 500、BasketballDrive 500、BQTerrace 600。C 为 BasketballDrill 500、BQMall 600、PartyScene 500、RaceHorsesC 300。E 为 FourPeople、Johnny、KristenAndSara 各 600。每方法 48 点，五方法 240 点。
5. 程序与产物　EncoderApp、DecoderApp，分析器只核验可构建。关闭观察器与额外公共优化。记录程序及输入哈希、完整参数、HHI 位数及文件字节、逐帧 MD5、重建摘要、Y/U/V 质量与编解码 CPU 秒，保存失败日志。
6. 写表与回传　每组完成自动写表。回传 reports/、原生计划和身份、逐点质量与一致性表。对每个参考独立计算分量和 6:1:1，再对十二片名等权。缺失曲线不补。
7. 本轮验收　仅离线预检并模拟调度，不提交正式队列。请回复最小复制清单、无参数运行与汇总命令、输出位置和实际验证结果。
```
