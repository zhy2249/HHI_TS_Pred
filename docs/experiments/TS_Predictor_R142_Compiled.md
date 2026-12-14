# R142 编译期固定版本

2026-12-14，源码 b1da4df，分支 codex/ts-r85-ra-support。本次只修订版本选择和校验。旧版 a692cee 在无重排配置回到 R82，详见[原实验记录](TS_Predictor_R141_R142_Mix.md)。新版编码器和解码器均由同一组宏选定，RA、LB 使用相同程序。两种配置原有的参考结构仍由各自的编码配置文件给出。

## 选择方法

在 [TypeDef.h](../../source/Lib/CommonLib/TypeDef.h) 里设置，保持其余 TS 宏的继承关系。每次切换请在独立构建目录重编两个程序。

| JVET_BJUT_TS_R82 | JVET_BJUT_TS_R142 | 编译后的工具 |
| ---: | ---: | --- |
| 1 | 1 | 固定 R142，含 R82 基础工具，掩码 7 |
| 1 | 0 | 固定 R82，掩码 7 |
| 0 | 0 | 关闭该实验系列，保留 Current 默认路径 |
| 0 | 1 | 缺少依赖，编译报错 |

交付包内已设置两个宏为 1。Git 工作树保留默认的 R82=1、R142=0。旧环境变量 TS_R82_MODE 不再选择版本，即使显式设为 0 也不能让 R142 程序运行 Current。正式对照沿用原重训练 Current 程序 0b22a34，旧脚本通过环境变量切换的同程序计时不能用于新构建。

## 实现

[SequenceParameterSet.h](../../source/Lib/CommonLib/SequenceParameterSet.h) 定义编译期版本、工具掩码和符号开关。[EncLib.cpp](../../source/Lib/EncoderLib/EncLib.cpp) 不再查询重排序数量来选择版本。[TsTemporal.h](../../source/Lib/CommonLib/TsTemporal.h) 直接引用编译期版本，实际事件发生与否仍由因果邻块、参考图可用性和当前语法位置决定。

[VLCWriter.cpp](../../source/Lib/EncoderLib/VLCWriter.cpp) 仍写入已有的 8 位版本和 3 位工具掩码。没有增加新信令。[VLCReader.cpp](../../source/Lib/DecoderLib/VLCReader.cpp) 只比较编译版本与收到的标记，版本不符、掩码不符或标记缺失会在解析 SPS 时立即报错。R142 程序不能用于解码 R82 或未带该扩展的 Current 码流。原有单切片、单 tile、4:2:0 和关闭 WPP 的适用条件保持不变。

LB 现在也走 R142 的适用分支，不能沿用以前对 LB 码流与 R82 一致的结论。LB 由用户另测，本次没有启动 LB 编码、解码、回放或效率测试。

## 文件

- `runs/ts_r142_unified/source` 为已开启 R142 的完整目录。
- `runs/ts_r142_unified/delivery/R142-compiled-source.zip` 包含 410 个受控源码文件，可放入对应工程根目录。
- `runs/ts_r142_unified/delivery/R142-compiled-update.zip` 仅包含相对上一版 R142 变化的 6 个文件。只适用于该版本，保留 source 目录结构复制。
- 两包任选其一。可执行 `python3 -B scripts/ts_r142_compiled_package.py --out <新目录>` 从固定提交重建交付文件。两个包已从 Git 独立生成并比对，校验见 [交付指纹](results/r142_compiled/sources.json)。

```bash
cmake -S . -B build-r142
cmake --build build-r142 --target EncoderApp DecoderApp --parallel 1
```

默认构建可能使用工程根目录下的 bin/release。保留两套程序时应分别保存编解码器，避免同名程序互相覆盖。

## 实际检查

[程序、日志及测试输入指纹](results/r142_compiled/checks.json)。两个版本分别用单线程 Release 构建，关闭 LTO 并保留行号。第一次尝试的 -O1 在未修改的 Picture.cpp 遇到编译器告警，恢复 -O3 后两个目标均构建成功。两个宏均为 0 时另对三个修改过的编解码入口做了语法编译检查，没有运行 Current 编码。

- 使用 [RA 启动检查](../../scripts/ts_r142_profile_check.py) 进入真实 EncoderApp 的参数解析和 SPS 初始化，在读取图像前停止。默认环境、TS_R82_MODE=7、TS_R82_MODE=0 和多个旧开关同时存在四种情形下，两个程序各自保持编译版本。
- 使用既有 BQMall 起点 256、QP37、RA 33 帧的 R82 和 R142 码流。两套 DecoderApp 各自解同版本时 33 帧 MD5 全部匹配，互换输入在 SPS 处报版本不符。两个版本还分别拒绝错误工具掩码和缺少版本扩展的 SPS。
- [SPS 测试](../../scripts/ts_profile_sps_test.cpp) 恢复编码器专用的参考列表 POC。初次直接使用解码端 SPS 时缺少此输入。按真实 GOP 顺序补齐 32 个常规表项和 5 个起始表项后，两个版本均逐字节还原 131 字节的 SPS 数据。编解码主程序未修改参考列表。
- [资源采样](results/r142_compiled/resources.json) 记录本次单核构建及测试。两套构建顺序执行，独立 SPS 测试的编译有短暂重叠。没有写入编码检查点。采样前发生的 WSL 启动标识变化未作原因推断。

## 脚本交接

1. 代码 b1da4df，分支 codex/ts-r85-ra-support，新目录 ts_r142_unified，旧结果目录不覆盖。
2. 按表选定版本，两端同宏，RA 和 LB 同版本。核对 TS encoder profile 和 TS decoder profile 两行均为预期版本，mask=7。
3. 正式参考独立使用重训练 Current 0b22a34。不得通过原有 TS_R82_MODE=0 关闭新版工具。
4. 本轮只做程序入口、SPS 和既有 RA 33 帧解码检查。LB 由用户测试，不发新任务。
5. 编解码使用同版 EncoderApp 与 DecoderApp。新旧版本均保留代码、宏和程序身份。
6. 记录启动标识、版本、掩码、哈希及不匹配时的退出原因。历史 LB R82 的数据不计入新版 R142。
7. 本轮没有新增 BD-Rate 或耗时结论，不自动执行全帧测试。
