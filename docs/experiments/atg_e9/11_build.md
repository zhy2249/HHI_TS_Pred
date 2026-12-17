# E9.9　编译、方法身份及回退

## 一　构建

S9 源码冻结在隔离工作树 `runs/atg_e9_20261217/versions/S9/HHI`。独立包 `E9-S9-HHI.zip`，纯源码包 `E9-S9-source-only.zip`。新建空目录后解压完整包，进入 HHI，先运行 `sha256sum -c --quiet E9-SHA256SUMS`，再运行 `make -j`。清单 1,371 个输入，摘要 `2e6b68e84447210efcba0ddf07118473a0c4ed8f8382a56b2d8311b23fd44225`。参考环境为 Linux x86-64、GCC 11.4、CMake 3.22、AVX2、Release，关闭 LTO。默认构建普通程序及分析器。源代码、短流和构建程序只作本地交接。

控制头 `source/Lib/CommonLib/Atg85Config.h` 中 `JVET_BJUT_ATG_E9` 默认为 14。将其编译为 0 可关闭 E9 标记。清除所有 HHI_ATG 环境项后只设一种模式。仅设 `HHI_ATG_E9=0` 退回 Current 路径，计时用原始重训练参考程序。额外公共提速均关闭。兼容性用独立的旧流比对和模式开关检查。计算效率核验应使用同一 CPU 与额定构建参数，不能用禁用查询后速度变慢的实验程序代替 Current。

## 二　方法表

|编号|方法|程序和运行环境|mode|SPS 标记|
|---|---|---|---:|---|
|0|Current|原始重训练程序|原始程序|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S3-8|S3，HHI_ATG_E9=8|19|0xe918|
|3|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|4|S9-14|S9，HHI_ATG_E9=14|25|0xe91e|
|5|S9-15|S9，HHI_ATG_E9=15|26|0xe91f|
|6|S9-16|S9，HHI_ATG_E9=16|27|0xe920|
|7|S9-17|S9，HHI_ATG_E9=17|28|0xe921|

S9 默认编译对应 `ATG E9 encoder compiled=14 revision=S9` 加表列 mode。解码端读出对应 E9 profile。旧版本程序不得接收不认识的新码流。S3、S8 的原程序分别显示 `revision=S3` 和 `revision=S8`。CP3 单独显示 `revision=CP3` 和 E8.5 profile 5。站点如改编译默认值，应相应核验启动行。复核资料见[结果目录](../results/atg_e9_20261217/part4/README.md)。

## 三　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md 实现本轮实验脚本。
1. 轮次与源码　test_ATG_E99_LB_BCE，HHI_TS_pred 的 codex/atg-e9-lab 文档分支，源码用本地 E9-S9-HHI.zip 及配套 S8、S3、CP3 和重训练 Current，按 docs/experiments/atg_e9/11_build.md 的两节表格及清单核验。
2. 方法与顺序　11_build.md 第二节的 0 至 7，独立构建，逐一验证启动行和解码 SPS。主比较为 4 至 7 对 0、1、2、3。
3. 对照与通道　重训练 Current 使用 retrained_cabac_anchor_20261211 记录的独立参考，所有方法同轮实测。Current 用 LBeu1，各候选用 LBeu2，核对两通道工具参数相同，以站点原生模板预检。
4. 测试矩阵　LB_HIGH，NumSignPred=4，QP22、27、32、37，起始 0 步长 1。B 为 MarketPlace 600、RitualDance 600、Cactus 500、BasketballDrive 500、BQTerrace 600。C 为 BasketballDrill 500、BQMall 600、PartyScene 500、RaceHorsesC 300。E 为 FourPeople、Johnny、KristenAndSara 各 600。每方法 48 点，八方法 384 点。
5. 程序与产物　EncoderApp、DecoderApp，分析器只核验可构建。关闭观察器与额外公共优化。记录程序及输入哈希、完整参数、HHI 位数及文件字节、逐帧 MD5、重建摘要、Y/U/V 质量与编解码 CPU 秒，保存失败日志。
6. 写表与回传　每组完成自动写表。回传 reports/、原生计划和身份、逐点质量与一致性表。对每个参考独立计算分量和 6:1:1，再对十二片名等权。缺失曲线不补。
7. 本轮验收　仅离线预检并模拟调度，不提交正式队列。请回复最小复制清单、无参数运行与汇总命令、输出位置和实际验证结果。
```
