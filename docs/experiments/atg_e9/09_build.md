# E9.8　构建和固定模式核验

## 一　冻结与回退

2026-12-17。源码是隔离工作树的 `runs/atg_e9_20261217/versions/S8/HHI`，以 `E9-SHA256SUMS` 冻结 1,371 项编译输入，清单摘要为 `b9886891f35e4f71b0f665e247f5c52800902b4659996bd0b7b87893fe1a0cbb`。本地完整交接包 `E9-S8-HHI.zip`，仅源码包 `E9-S8-source-only.zip`。所有模型固定，运行不依赖训练数据。独立 Linux x86-64 工作目录中先执行 `sha256sum -c --quiet E9-SHA256SUMS`，再执行 `make -j`。本地 GCC 11.4、CMake 3.22、AVX2、Release，关闭 LTO。已覆盖普通编解码器和分析器构建。文件摘要、声明和测试见[复核表](../results/atg_e9_20261217/part3/README.md)。

默认 `source/Lib/CommonLib/Atg85Config.h` 的 `JVET_BJUT_ATG_E9` 为 10。编译成 0 可禁用 E9 标记。早期工具有独立默认值，基准必须核对程序身份。清除 `HHI_ATG_E81`、`HHI_ATG_E82`、`HHI_ATG_E83`、`HHI_ATG_E84`、`HHI_ATG_E85` 及 `HHI_ATG_E9` 后再选单一环境变量。运行 S8 编码器，仅设 `HHI_ATG_E9=0` 回到无 E9 标记的 Current 路径，正式耗时使用独立重训练程序。解码器按 SPS 选择，不依赖编码端环境。旧程序无法识别 S8 新流，应报错退出。控制检查覆盖有效选择、非法编号、前导零、冲突、各代标记、普通与分析解码、旧程序拒绝未知标记。

## 二　模式和标记

|编号|运行名|程序和选择|mode|标记|
|---|---|---|---:|---|
|0|Current|重训练独立参考|原始程序|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S3-8|S3，HHI_ATG_E9=8|19|0xe918|
|3|S8-10|S8，HHI_ATG_E9=10|21|0xe91a|
|4|S8-11|S8，HHI_ATG_E9=11|22|0xe91b|
|5|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|6|S8-13|S8，HHI_ATG_E9=13|24|0xe91d|

S8 编码启动含 `ATG E9 encoder compiled=10 revision=S8` 和表中的 mode。S8 解码启动含 `revision=S8 source=SPS`，读取后显示对应的 E9 profile 10、11、12 或 13。S3 显示 `revision=S3`，CP3 显示 `revision=CP3`。E8.4 额外公共提速关闭。方法 6 专作信息来源和硬件代价对照，本次六档同核计时未含它。

## 三　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md 实现本轮实验脚本。
1. 轮次与源码　test_ATG_E98_LB_BCE，HHI_TS_pred 的 codex/atg-e9-lab 文档分支，源码用本地 E9-S8-HHI.zip 及配套 S3、CP3 和重训练 Current，按 docs/experiments/atg_e9/09_build.md 的两节表格及清单核验。
2. 方法与顺序　09_build.md 第二节的 0 至 6，独立构建，逐一验证启动行和解码 SPS。主比较为 3 至 6 对 0、1、2。
3. 对照与通道　重训练 Current 使用 retrained_cabac_anchor_20261211 记录的独立参考，所有方法同轮实测。Current 用 LBeu1，各候选用 LBeu2，核对两通道工具参数相同，以站点原生模板预检。
4. 测试矩阵　LB_HIGH，NumSignPred=4，QP22、27、32、37，起始 0 步长 1。B 为 MarketPlace 600、RitualDance 600、Cactus 500、BasketballDrive 500、BQTerrace 600。C 为 BasketballDrill 500、BQMall 600、PartyScene 500、RaceHorsesC 300。E 为 FourPeople、Johnny、KristenAndSara 各 600。每方法 48 点，七方法 336 点。
5. 程序与产物　EncoderApp、DecoderApp，分析器只核验可构建。关闭观察器与额外公共优化。记录程序及输入哈希、完整参数、HHI 位数及文件字节、逐帧 MD5、重建摘要、Y/U/V 质量与编解码 CPU 秒，保存失败日志。
6. 写表与回传　每组完成自动写表。回传 reports/、原生计划和身份、逐点质量与一致性表。对每个参考独立计算分量和 6:1:1，再对十二片名等权。缺失曲线不补。
7. 本轮验收　仅离线预检并模拟调度，不提交正式队列。请回复最小复制清单、无参数运行与汇总命令、输出位置和实际验证结果。
```
