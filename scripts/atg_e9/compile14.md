# E9.14　S14 的构建、标记和回退

## 一　身份与复核

源码冻结在独立研究工作树的 `runs/atg_e9_20261217/versions/S14/HHI`。本地完整包为 `E9-S14-HHI.zip`，另有仅含 source 目录的 `E9-S14-source-only.zip`。模型为内置常量，没有按测试片名或外部文件在线装载模型。Linux x86-64，GCC 11.4，CMake 3.22，Release，AVX2，关闭 LTO。

清单 `E9-SHA256SUMS` 覆盖 1,375 项构建输入，SHA-256 为 `bd8c84bfb171d7db66a972159082b936994c9cfeb5935928d55c1793a4965856`。WSL 在首次写出副本时重启，未完成的快照已移出发布路径。重新核对冻结参数、源码文件和独立副本后构建。使用完整包的 HHI 目录，依次执行 `sha256sum -c --quiet PACKAGE-SHA256SUMS`、`sha256sum -c --quiet E9-SHA256SUMS`、`make -j` 和 `python3 scripts/atg_e9/verify_s14.py`。可选短流包解压在 HHI 的上级目录，用于码流和标记检查。单独执行 `python3 scripts/atg_e9/check_law14.py source/Lib/CommonLib/Atg9Calibration.h` 可复核小规模穷举和整数更新。

控制头 `source/Lib/CommonLib/Atg85Config.h` 的 `JVET_BJUT_ATG_E9` 编译默认仍为 18，未指定时沿用 S10-18。清空旧实验的 HHI_ATG 环境变量，仅设所需的一项。显式设 `HHI_ATG_E9=0` 选择无标记的 Current 分支。计时和基准均用独立原始重训练程序。编译期关闭 E9 时早期工具仍按各自宏控制。S14 不替换旧标记。

## 二　方法顺序

|编号|方法|独立版本与环境|mode|SPS|
|---|---|---|---:|---|
|0|Current|原始重训练参考|原版|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|3|S10-20|S10，HHI_ATG_E9=20|31|0xe924|
|4|S13-22|S13R1，HHI_ATG_E9=22|33|0xe926|
|5|S13-24|S13R1，HHI_ATG_E9=24|35|0xe928|
|6|S14-26|S14，HHI_ATG_E9=26|37|0xe92a|
|7|S14-27|S14，HHI_ATG_E9=27|38|0xe92b|
|8|S14-28|S14，HHI_ATG_E9=28|39|0xe92c|
|9|S14-29|S14，HHI_ATG_E9=29|40|0xe92d|
|10|S14-30|S14，HHI_ATG_E9=30|41|0xe92e|

检查 S14 编码日志的 `compiled=18 revision=S14` 和 mode。解码器从 SPS 读 profile，使用未知标记应报错。控制检查包含旧标记的正例与旧应用对新标记的拒绝。正式兼容性仍限本研究的配套软件。

[算法](21_joint.md) · [数据与身份](../results/atg_e9_20261217/part8/README.md)

## 三　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md，仅进行短窗预检。
1. 轮次与源码　test_ATG_E914_short，HHI_TS_pred，codex/atg-e9-lab 文档分支。本地 E9-S14-HHI.zip 以及独立的重训练 Current、CP3、S8、S10、S13R1。按 docs/experiments/atg_e9/22_build.md 核验身份。
2. 方法与顺序　按 22_build.md 第二节编号 0 至 10，互斥环境清空，每次只指定一个模式，使用匹配的普通解码器。
3. 对照与通道　重训练 Current 对应 retrained_cabac_anchor_20261211 和 LBeu1，候选 LBeu2。核对通道构建及输入，分别直接对比 Current、E85-M、S10-20 与 S13R1。
4. 测试矩阵　LB_HIGH，NumSignPred=4，步长 1，QP22/27/32/37。RaceHorsesC 起始 160 连续 3 帧，FourPeople 起始 448 连续 3 帧，RitualDance 起始 256 连续 8 帧。每方法 12 点，共 132 个模拟点。片名和窗口分开。
5. 程序与产物　EncoderApp、DecoderApp，构建 DecoderAnalyserApp。关闭额外公共优化和跟踪。预留完整命令、输入及程序摘要、净位数、文件总字节、各分量 PSNR、帧哈希、编解码 CPU 秒。
6. 写表与回传　按组输出 reports/ 运行计划、身份和逐点状态。Y/U/V 各自积分后按 6:1:1 加权，不补无效点。
7. 本轮验收　只做本地离线构建及模拟调度，回传最小复制清单、无参数入口、结果位置和预检状态。禁止提交正式作业和启动全帧实验。
```
