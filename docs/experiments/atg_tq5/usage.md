# TQ5　实测工程与复核

## 身份

工程包 TQ5-HHI.zip 含 HHI 目录、源码、配置和依赖。源码包 TQ5-source.zip 只有 source 目录，使用 CabacModelTraining Z1 的配套根目录及依赖。补丁 TQ5.patch 以该集成版 Z1 为基线，覆盖 15 个源文件。直接选择完整工程可避免混用旧头文件。上一版和本版的权值、阈值和表地址均相同。

在空目录解压完整工程。只在独立副本中编辑 source/Lib/CommonLib/TypeDef.h，保留 CABAC_RETRAINED_INIT 为 1。每个对照用独立副本。编解码两端必须匹配。给出以下复核通道。

| JVET_BJUT_ATG_E10 | JVET_BJUT_TQ5 | 预期身份 | 用途 |
|---:|---:|---|---|
| 0 | 0 | Current | 原始重训练基线 |
| 2 | 0 | 5D01 | W1 |
| 3 | 0 | B501 | J3-Add |
| 2 | 1 | D512 | W1 输出重建 |
| 3 | 1 | D513 | 默认，J3 输出重建 |
| 3 | 2 | D523 | 输出端不保留概率标记 |
| 3 | 3 | D533 | J3 写回参考图 |
| 3 | 4 | D543 | J3 只处理首切片为 I 的图像 |
| 3 | 5 | D553 | J3 写回参考图，取消概率标记 |

其他组合没有进入本轮结果。组 1 和组 0 不启用 TQ5。以上标识只对应原始冻结权值。以编解码启动行及码流实际标识为准。保留的 CabacModelTraining 工具只识别熵模型，不负责给 TQ5 分配实验身份。本轮无需运行训练器、外部计划文件、运行时模型切换或额外参数。

## 构建与原生小样

平台为 Linux、GCC 11.4、CMake 3.22、Release，未启用 LTO。以下命令使用一个单独配置的工程副本。发布包默认 3 配 1。要复算下面的闭环示例，先在独立副本中设 3 配 3，再从 HHI 根目录执行。将 VIDEOS 设为 8 位 4:2:0 原始视频所在目录的绝对路径。

~~~bash
make -j
ROOT="$(pwd)"
RUN="$(mktemp -d)"
cd "$RUN"
"$ROOT/bin/release/EncoderApp" -c "$ROOT/cfg/encoder_lowdelay_nx2High.cfg" \
  -c "$ROOT/cfg/per-sequence/RaceHorsesC.cfg" \
  -i "$VIDEOS/classC/RaceHorses_832x480_30.yuv" -fs 160 -f 3 -q 37 \
  --TemporalSubsampleRatio=1 --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  --OutputBitDepth=10 -b test.bin -o enc.yuv
"$ROOT/bin/release/DecoderApp" -b test.bin -o dec.yuv \
  --OutputBitDepth=10 --SEIDecodedPictureHash=1
cmp enc.yuv dec.yuv
~~~

核对每帧 MD5、程序身份和文件。F3 与 F5 的参考本身已改变，第一帧之后的模式和色度都可能改变。F1、F2、F4 的哈希覆盖保留的参考重建，普通输出文件包含额外亮度恢复，须另做文件和信号核验。使用无缩放、逐帧、单层、单切片整图。没有验证子图抽取、字段编码或外部后处理叠加。

## 复算资料包

资料包解压后从 TQ5 目录执行。Python 3 仅使用标准库。不要使用关闭断言的优化选项。第一条命令仅读取数据、核验校验值、整数算例和四点曲线，不执行编码。第二条命令需要已设置好宏并编译的 HHI 和相同原始视频，输出路径必须尚不存在。

~~~bash
python3 verify.py
python3 reproduce.py --hhi "$ROOT" --mode 3 --sequence RaceHorsesC --qp 37 \
  --input "$VIDEOS/classC/RaceHorses_832x480_30.yuv" --output one-F3
~~~

更换为模式 5 时使用 3 配 5 的独立工程。两种模式都可用 --decode-only --stream 指定已经产生的实验码流。脚本核对片段和配置的内容指纹、启动标识、逐帧校验与发布记录。没有随包发送媒体、原始轨迹、视频码流、重建文件或可执行程序。F3、F5 闭环窗口属于开发数据。不得把 F1 的 32 帧结果视为 F3 或 F5 的长窗结果。
