# TQ6　构建、复现与版本控制

## 选择实验

优先解压 TQ6-HHI.zip，直接使用其中的 HHI 目录。TQ6-source.zip 只包含 source/，可在配套 TQ5-HHI 的独立副本中替换该目录。TQ6.patch 以 TQ5-solo-source.zip 为起点。原工程和旧包均保留。两个源码包的 source 文件完全一致。运行不读取外部权值，不需要训练器。

所有切换位于 `source/Lib/CommonLib/TypeDef.h`，保留 `CABAC_RETRAINED_INIT 1`。下表三列顺序固定。每个实验使用独立的干净工程，编解码两端一致。以实际宏值和运行身份为准，E10 原注释中的默认 3 属于旧版。

| JVET_BJUT_ATG_E10 | JVET_BJUT_TQ5 | JVET_BJUT_TQ6 | 版本 | 默认权值身份 |
|---:|---:|---:|---|---|
| 0 | 0 | 1 | S1 共享残差，交付默认 | D661 |
| 0 | 0 | 2 | S2 滤波前亮度 | D662 |
| 0 | 0 | 3 | S3 重算残差，等输出核对 | D663 |
| 0 | 0 | 0 | 重训练 Current | 原始 |
| 0 | 3 | 0 | 旧 F3 | D603 |
| 0 | 5 | 0 | 旧 F5 | D605 |
| 3 | 0 | 0 | J3-Add | B501 |
| 3 | 0 | 1 | J3-Add 加 S1 | D713 |

不要直接改旧码流标识。S3 对 S1 的标识替换仅用于检验同一批系数经过两套残差实现是否可逐样本重现。S3 未开展独立全流程编码搜索。TQ6 禁止同时启用 TQ5 或组 1。组 2 兼容位置保留，未在本轮测试。

## 编译和单点核验

从完整工程的 HHI 根目录运行。Linux GCC 11.4，Release，关闭 LTO。本次全目标编译使用 `make -j HHI_JOBS=3`。主结果沿用 LB_HIGH，符号预测 4，逐帧，无缩放。把 VIDEOS 指向原始 8 位 4:2:0 视频上层目录。

~~~bash
make -j
ROOT="$(pwd)"
RUN="$(mktemp -d)"
cd "$RUN"
"$ROOT/bin/release/EncoderApp" \
  -c "$ROOT/cfg/encoder_lowdelay_nx2High.cfg" \
  -c "$ROOT/cfg/per-sequence/RaceHorsesC.cfg" \
  -i "$VIDEOS/classC/RaceHorses_832x480_30.yuv" -fs 160 -f 3 -q 37 \
  --TemporalSubsampleRatio=1 --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  --OutputBitDepth=10 -b test.bin -o enc.yuv
"$ROOT/bin/release/DecoderApp" -b test.bin -o dec.yuv \
  --OutputBitDepth=10 --SEIDecodedPictureHash=1
cmp enc.yuv dec.yuv
~~~

检查启动输出 TQ6 S1 E10=0 identity=0xD661 和三个逐帧 MD5。正式发布的 S1 版压紧了五个掩码。前期 S1、S2 主试验使用等价的展开表示。发布 S1 重新解码全部八个点，同一版本分析器也全部通过。上例还实际复编并与展开版逐字节相同。回退时三项均设 0 并重新编译，已有的九帧 LB 小样码流和重建逐字节匹配。

## 复算和资料包

解压 TQ6-materials.zip，在其中的 TQ6 目录运行 Python 3.10 或更新版本。第一条命令只用标准库，不依赖媒体。第二条命令另需上述完整工程和原视频。使用现有码流时增加 `--decode-only --stream "$RUN/test.bin"`。输出目录须为新目录。完整位流指纹对不同编译环境敏感，若发生变化应先检查配置、构建及逐帧重建。

~~~bash
python3 verify.py
python3 reproduce.py --hhi "$ROOT" --sequence RaceHorsesC --qp 37 --mode 1 \
  --input "$VIDEOS/classC/RaceHorses_832x480_30.yuv" --output replay-S1
~~~

资料包收录本轮签名、派生点表、公式、掩码穷举、整数例子、重算程序及源码差异。离线工具直接从记录的率失真点、交叉误差和计时明细复算统计量。原始媒体、码流、重建、主机日志、可执行程序及大体积轨迹不随文档上传。原生检查需自行提供相同原视频。
