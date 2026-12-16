# 源码、开关和复核

## 一　交付身份

主交付是 `E84-F2-HHI.zip`。以实物 E8.3-F 的 `E83-SHA256SUMS` 为准，该清单 SHA256 为 `a30dc8f00a9765ccff8e8fd0584157db155176685c303b14ce9af7fce3e3f15d`。独立分支 `codex/atg-e84-decode` 从 E8.3 的文档提交 `037c678ff287d3ec74c110ec9a036696e9256a97` 建立。源码在独立资料包中，文档提交本身无法还原实验程序。

F2 的 1,362 项构建输入清单 SHA256 为 `5d4e95e4c8bef3842f77ab03595cf0d246c641d9b4afbb682c34086cbfab91cb`。相对原版只有以下六个源文件有差异。

|文件|作用|
|---|---|
|CommonLib/Atg84.h|生成的反查表、语法组求值函数与状态推进|
|CommonLib/Atg84Control.h|编译开关、默认值与参数检查|
|DecoderLib/BinDecoder.h|每个子流选择一次实现|
|DecoderLib/BinDecoder.cpp|把求行请求分派给 F2 或 J1|
|DecoderLib/VLCReader.cpp|打印从 SPS 确定的生效状态|
|App/DecoderApp/decmain.cpp|报告构建能力与请求，拒绝非法配置|

编码器、原概率表、E8.3 几何提取、CC-SAO、时域划分与 ALF 的原有源码保持不变。`E84-F2-source-only.zip` 用于同一 HHI 工程的独立副本。旧目录的生成文件、CMake 缓存和二进制不能作为构建来源。优先使用完整包。

## 二　控制

`JVET_BJUT_ATG_E84` 在 `source/Lib/CommonLib/Atg84Control.h` 中定义。正常启用 E8.3 与 S2 的构建默认 1。关闭宏重建可完全去掉 F2。`HHI_ATG_E84` 是解码端的单字符开关。默认随编译能力与前置实现。1 显式请求 F2，0 回到原有实现。当 S2 被关闭、使用诊断构建或未编入 F2 时，强行请求 1 会报错。

|码流|SPS 模式|正常构建下默认实现|
|---|---:|---|
|Current|0|原 Current|
|E4.1|1|原 E4.1|
|E8.2|3|原 S2|
|E8.3-F|5|F2，设 `HHI_ATG_E84=0` 恢复 J1|
|E8.3-L|6|原 J1 的轻量模式|

确认正常构建出现 `compiled=1 requested=1 implementation=F2 common=off`，同时核对 F 流的 `ATG E8.4 SPS active=1`。只看启动行不足以证明读的是 F 流。原始编码程序仍只需 `HHI_ATG_E83=1` 选择 F。编码端没有 E8.4 比特流标志。

## 三　最短复核

在独立目录解压完全工程和本机保存的 `E84-streams-local.zip`。两者顶层分别为 HHI 和 streams。进入 HHI 后运行以下命令。

```bash
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E84-F2-SHA256SUMS
make -j
s=../streams/lowdelay_RaceHorsesC_s224_f3_q37
HHI_ATG_E84=0 bin/release/DecoderApp -b "$s/v5.bin" -o j1.yuv
HHI_ATG_E84=1 bin/release/DecoderApp -b "$s/v5.bin" -o f2.yuv
cmp j1.yuv f2.yuv
python3 scripts/atg_e84/report_checks.py ../streams
```

已在无 CMake 缓存的独立副本从零完成 `make -j`，12 个默认目标均构建成功。使用 WSL、GCC 11.4、CMake 3.22.1、C++17、Release、LTO 关闭。沿用 E8.3 的 Makefile，未安装 Ninja 时用 Unix Makefiles，内层默认五个编译任务。复现完整的基线恢复与计时命令见包内 `START-E84.md`。

除了 90 条流的逐帧哈希与整份 YUV 摘要，另对 RaceHorsesC 224、三帧、QP37 做了一次新编码。9,825 字节的完整文件与原版 F 字节相同，编码端重建相同。最初的单点脚本路径写错，在启动编码前报错，改为调用随包 E8.3 的 `point83.py` 后完成。关闭编译、运行时回退、独立重建、SSE4.1、AVX 和诊断程序以及无效请求合计 18 项通过。两版源文件在不同绝对路径下构建，二进制摘要可能不同。

## 四　公共优化分包

`E84-D1-common-HHI.zip` 单独存放早期公共优化。该包与 F2 平行，均从 E8.3 工程开始，不能在同一个目录叠加。D1 中同名环境变量 `HHI_ATG_E84` 的含义是十进制掩码，1 为 CC-SAO，2 为时域网格，4 为 ALF 参数缓存，8 为固定滤波双通道计算，0 全关。D1 的默认掩码随架构和诊断能力决定，本机普通版为 15。F2 不支持该公共掩码。此包作为工程研究备份，任何 D1 收益都不进入 F2 评价。

## 五　脚本需求交接单

1. 轮次目录 `test_E84_F2_decode`。以 `E84-F2-HHI.zip` 为输入，按本章及包内 `START-E84.md` 复原 E8.2 和原版 J1。
2. 运行顺序轮换 Current、J1、F2、SelfCurrent。分别用原 E8.2 读 v0、原 F 读 v5、新 F2 读 v5、新程序读 v0。主工程宏为 1。F2 的两个生效标识必须匹配。D1 不得参与。
3. 不进服务器公共队列。沿用本地 LB_HIGH 原码流，Current 同轮实测为 100%，另做相同二进制分母对照。
4. 三帧主测和 32 帧八点均为 C/E 两片名、QP22/27/32/37。起点按输入清单。三帧加旧程序读 Current 和新程序回退 F 两路，共 288 次。八点长窗四路四轮 128 次。均不含预热。
5. 只运行 DecoderApp。关额外统计，保留每帧哈希。同机同核、相同编译条件和指令集，计时不输出重建。另存正确性抽查和程序指纹。
6. 每组生成逐次、逐点、逐轮、汇总表，回传 reports/ 及命令、程序摘要、核号和异常记录。无新四点曲线，不填 BD-rate。
7. 本轮已经完成本地复核。交接仅供复测预检，后续执行范围由用户决定。需要配套入口时回复最小复制清单、无参数运行和汇总命令、预检结果。不得自动启动正式全帧任务。
