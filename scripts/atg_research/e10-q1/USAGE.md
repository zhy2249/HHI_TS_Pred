# NJ3-Q1　冻结权值的 Q 语法族拆分

本工程继承 NJ3，完整模式 386 使用 N1-M30、N4-S、N5-S，其他部分使用 BVI-DVC 训练的 R1 组三。权值内置。使用原工程 COPYING。原始工程与原模型请单独保留。

## 开关

只改 `source/Lib/CommonLib/TypeDef.h` 中 `JVET_BJUT_NJ3_MODE`。重新编译后运行，程序在 `bin/release/`。不需要环境变量、模型文件或命令行模式选择。仅替换 `source/` 需匹配 NJ3 版 HHI 工程。

```bash
HHI_JOBS=4 make -j
```

0 回到重训练 Current。1～454 保持 NJ3 的模式含义。默认 386，预期 `NJ3-Q1 R1 encoder mode=386 identity=0xAC82`。编码时打印宏和实际写出的身份。非零版解码器依码流标识读取 0、老 NJ3 和新增模式。新模式需匹配本次解码器。详细映射看本工程 `Q1-modes.csv`，旧版开关查 `NJ3-modes.csv`。

| 模式 | 启用范围 |
|---|---|
| 455 | Empty，保留实验信令和输入维护，关闭所有权值修正 |
| 456 | 仅 Q，0xBE02 |
| 457 | 仅宏 386 中的 N1～N6，0xBE03 |
| 458～467 | 仅开启 Q06、07、08、11、14、15、16、17、18、19 中的一项，按此顺序 |
| 468～477 | 从 386 中去掉对应一项 |
| 478～487 | 从 Q 合开中去掉对应一项 |
| 488～497 | 在六项基础上增加对应一项 |
| 498～505 | 四种精简组合，每组先独立启用，再加上六项 |

Q12 原本没有额外权值。仅开它与 0 相同，从 386 去掉它仍使用 386。查表状态统计及离线归因程序不参与常规编解码。更新权值或定义时必须另分配新码流身份。

## 本地重建核对示例

```bash
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BQMall.cfg -i /path/to/BQMall.yuv -fs 64 -f 32 -q 32 -o enc.yuv -b test.bin --SEIDecodedPictureHash=1 --OutputBitDepth=10
bin/release/DecoderApp -b test.bin -o dec.yuv --SEIDecodedPictureHash=1 --OutputBitDepth=10 --UpscaledOutput=2
cmp enc.yuv dec.yuv
```

RA 使用 cfg/encoder_randomaccess_nx2High.cfg。实际测试起点、帧数、帧内周期和基线哈希见结果包 cases.csv。此为短窗研究版。
