# NJ3-Q2　宏 386 中的预测模式与 LFNST 索引共享权值实验

本工程从 NJ3-Q1 交付包独立复制。只改 Q06 和 Q14 及所需的任务分派，不改变决策、其他家族或参考图管理。沿用原 COPYING。常规编解码直接使用程序内的定点权值，不依赖训练程序、外部模型或模式配置文件。

## 使用

在 HHI 目录修改 `source/Lib/CommonLib/TypeDef.h` 中的 `JVET_BJUT_NJ3_MODE`。无其他选组开关，重新编译后生效。默认 508，对应 0xB103。0 恢复重训练 Current。1～505 保持父版的身份。完整列表见 Q2-modes.csv，逻辑名称与合并开关见 Q2-links.csv，Q2-banks.csv 记录实际模型编号。只替换 source 的用户需使用相同版本 NJ3-Q1 宿主。

```bash
HHI_JOBS=3 make -j
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BQMall.cfg -i /path/to/BQMall.yuv -fs 64 -f 32 -q 32 -o enc.yuv -b test.bin --SEIDecodedPictureHash=1 --OutputBitDepth=10
bin/release/DecoderApp -b test.bin -o dec.yuv --SEIDecodedPictureHash=1 --OutputBitDepth=10 --UpscaledOutput=2
cmp enc.yuv dec.yuv
```

默认实际写出时应看到 `mode=508 identity=0xB103`。非零实验程序按 SPS 中的标识解码。合法范围 0～719。原 Q1 解码器不能读取新增身份。RA_HIGH 使用 cfg/encoder_randomaccess_nx2High.cfg。仅作研究实验，不用于旧标准解码器。

| 版本 | 仅 Q06 | 仅 Q14 | 两族合开 | 回填完整 |
|---|---:|---:|---:|---:|
| R　原版 | 458 | 462 | 506 | 386 |
| S　开发集选定的有符号主方案 | 509 | 510 | 511 | 508 |
| K　紧凑有符号 | 518 | 519 | 520 | 517 |
| V　非负倍率 | 568 | 569 | 570 | 567 |

507 表示宏 386 关闭 Q06 和 Q14。Only06 表示仅更换 Q06，Q14 仍用原模型。No06 表示完全关闭 Q06，Q14 使用对应新模型。06.1～06.4 为预测类型、TIMD 相关、亮度参考与候选索引、其他预测工具。14.1～14.4 为帧内起始、帧内后续、帧间起始、帧间后续。若多个逻辑组合共用同一身份只计一次。
