# 修复版 Current 的源码来源与短码流验收

2026-12-01 起，后续 TS 研究使用分支 `codex/ts-predictor-bugfix-anchor`。其父版本为 `experiment/ts-predictor-study@0c3b223f99c8fd2079c1c8123da80a317dc77188`，同步后的源码提交为 `2605209416fd54ea510f2e5545be5a90ce2109da`。独立参考为 `HHI_baseline_fixed_2`。参考仓库提交 `57cff82d05657681e6ea644447fcb8a72bef791d` 的 `source/` 与修复提交 `f0464cb4c301ca05ad14dcb990033553bcb63bc2` 相同。

## 源码核对

参考库与其前一版之间有 14 个源码文件变化。参考工作树的 322 个受版本控制源码文件与独立构建使用的归档逐字节一致。与 TS 项目实际父版本交叉比较后，需要同步的源文件为 `CommonLib/UnitTools.cpp` 和 `CommonLib/UnitTools.h`。

- `AffineMergeCtx::mvFieldNeighbours` 的布局为 `[候选][控制点][参考列表]`。在 `PU::getAffineMergeCand` 中，B slice 左邻的 L1 运动信息写入 `[pos][0][1]`。旧写法写入控制点 1 的 L0 槽位。
- `PU::getInterMergeSubPuMvpCand` 在读取共位图候选、写入或清除中心运动信息、以及子块缺少可用运动向量时回退到中心运动信息这三处，按参考库使用相同的控制点和列表顺序。参考库对部分读写保留了 `JVET_TRANSSION_BUGFIX` 的两个分支，其默认值为 1。
- 四参数 `PU::getGeoIntraMPMs` 使用参考库的 GEO 帧内候选生成函数。TS 工程已有的五参数实验重载限定在 `fgpmintraa1_2v0` 开启时编译。两套工程共同使用 `NNLF_USE_FLOAT=0`、`ENABLE_POST_CFE_CHANGES=0` 和 `JVET_TRANSSION_BUGFIX=1`。TS 工程仍由 `TypeDef.h` 选择实验。

使用两个 Release 构建的实际编译参数预处理 `UnitTools.cpp`。比对完整的 `getGeoIntraMPMs`、`getAffineMergeCand` 和 `getInterMergeSubPuMvpCand` 函数时，只归一化 `CHECK` 异常消息中的源文件名和行号，三者均一致。

## 短编码验收

使用相同的仓库配置和同一份原始 YUV。AI 和 LB 采用对应的 `nx2High` 配置，RA 另外加载 `cfg/per-class/classD_randomaccess.cfg`。每组只编码指定前缀，`TemporalSubsampleRatio=1`，输入为 8-bit 4:2:0，内部为 10-bit，开启 decoded-picture-hash SEI。TS 构建保留实验能力，实际模式通过两端启动日志的 `current` 和 `TypeDef.h default` 验收。

验收脚本比较两个独立编码器的完整二进制输出，同时让两边的 DecoderApp 各自读取对方的码流。逐 POC 比较编码端的 slice 类型、bits、十六进制 Y/U/V PSNR 和三分量 MD5，核对两个解码端对应 POC 的三分量 MD5 及 SEI 的 `(OK)`。码流和日志保存在本地独立目录，重建输出指向 `/dev/null`。

| 配置 | 序列 | 名义 QP | 实际编码 POC 顺序 | 两侧相同的码流字节 | 完整码流 SHA256 |
|---|---|---:|---|---:|---|
| AI | BasketballDrill | 22 | 0 | 40,679 | `b5c6aef96ee3342431825bf8f4175d3fd5c74166c0ba9305d5e3ac30a8c00a9f` |
| LB | BasketballPass | 27 | 0, 1, 2, 3, 4 | 10,053 | `65ae9c64e7eb1e0a92fbfdc86f2bb99ca6823f948a4cd66b41fcfd52fdcec35a` |
| RA | RaceHorses | 32 | 0, 4, 2, 1, 3 | 12,228 | `57e93d55dc4378920904cfe6d5e6c28e42008a3e1aea622c3fb4a4b0fc20ac7d` |

六次短编码产生三对逐字节相同的码流。每侧共 3 个 I 图像和 8 个 B 图像，全部 11 个 POC 的编码 bits、Y/U/V 十六进制 PSNR 和重建 MD5 相同。两个方向的交叉解码均为 11/11 帧 SEI 校验通过。对 LB 参考码流用新分支 DecoderApp 设置一次性函数断点，实测进入上述全部三个函数。更长序列、其它 QP、非默认工具和各实验模式的覆盖需另行验证。

**修复前版本的对照。** 从父提交 `0c3b223` 独立构建的 DecoderApp 也通过了三个参考码流的 11/11 帧 SEI 校验。同一提交的 EncoderApp 另按上表 RA 条件编码一次，所得 12,228 字节、SHA256 和逐 POC RD 均与修复版相同。这组样本支持新分支与独立参考在已测条件下相符，同时说明此次短测没有显示修复前后的编码差异。函数命中只证明执行经过该函数，修复对整套 CTC 的影响仍需独立证据。

额外对照使用的旧 EncoderApp 与 DecoderApp 的 SHA256 分别为 `d5c72d41bbe0659e624237f53b1f3a4bf860b918682fa398487d3a0c1f6aeda9` 和 `d5c02737411026d36769ed3ab0fa229e56ce244a21d1c1145f0b6b1325f6d64b`。七次短编码的日志和码流保存在本机 `runs/anchor_sync_20261201/bugfix-anchor-n4l3kj9e/`。

### 本次构建与输入指纹

两侧都使用 Linux x86_64、GCC 11.4.0、CMake 3.22.1、Release、关闭 LTO，运行时显示 AVX2。下表为本机实际文件的 SHA256，源码路径和构建环境会影响可执行文件指纹。

| 可执行文件 | 独立参考 | 新 TS 分支 |
|---|---|---|
| EncoderApp | `d5df8b853084bddcc7efed57654108fad69cec05263610328482cf325aed2b3a` | `792815fccc10c16da9635245342ad56f9551b5e215488b5d37642d59b834357b` |
| DecoderApp | `104cf7e8ee71364c29a3f7be58a2760cd9bb77fccdfa68671f7e184e80477087` | `216783953ec5627206196df586cc4cd2e6bda02d85c0cbbb9bdedd9149ccddbe` |

| 输入文件 | 完整文件 SHA256 |
|---|---|
| `BasketballDrill_832x480_50.yuv` | `4fe5d4974c442a3da5387c4083b9bec08302413d0774e01c419b4f3850f64803` |
| `BasketballPass_416x240_50.yuv` | `629671d615902dcca0632c3bbdbd7be6f1c339f80b30834dc325904e0da628ba` |
| `RaceHorses_416x240_30.yuv` | `7acc40cf8de083b465035eb2b2baf1dd4ee3ae49fbe4b143eeaf2e9677f054bb` |

## 复验命令

从本分支仓库根目录执行。参考构建从固定提交导出到独立目录，以便参考库原有的 CMake 复制步骤只写该目录。

```bash
set -eo pipefail
b=build/anchor-sync-20261201
mkdir -p "$b/ref-src"
git -C ../HHI_baseline_fixed_2 archive 57cff82d05657681e6ea644447fcb8a72bef791d \
  CMakeLists.txt cmake source thirdparty | tar -xf - -C "$b/ref-src"
cmake -S "$b/ref-src" -B "$b/ref" -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF
cmake --build "$b/ref" --target EncoderApp DecoderApp -j4
cmake -S . -B "$b/ts" -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF
cmake --build "$b/ts" --target EncoderApp DecoderApp -j4
python3 scripts/check_bugfix_anchor.py --reference-bin "$b/ref-src/bin/release" \
  --ts-bin "$b/ts/bin" --videos "${VIDEO_DIR:-$HOME/videos}" --out runs/anchor_sync_20261201
```

## 后续实验的参考数据

正式编码继续使用 Current 作为 anchor。新分支引用参考库登记的 `anchor_bugfix_20261201`。批量脚本默认从仓库顶层 `bin/` 取程序，默认工作簿也仍指向历史模板。采用上面的独立构建时，给原批量命令追加以下三个参数，避免使用上次实验留下的程序或基线。

```bash
--encoder build/anchor-sync-20261201/ts/bin/EncoderApp \
--decoder build/anchor-sync-20261201/ts/bin/DecoderApp \
--xlsm-template ../HHI_baseline_fixed_2/scripts/JVET-hhi.xlsm
```

修复版工作簿 SHA256 为 `eff9e252d97349cecbeab7df07b698ed9c5cd8a4d2bd53191c0bf93b0d6e2521`。旧分支和旧工作簿继续用于解释已有 R 系列结果。短测只检验此次编译的锚点一致性，正式工作簿的运行来源和完整性见参考库登记。[修复版参考数据登记](https://github.com/zhy2249/HHI_baseline/blob/57cff82d05657681e6ea644447fcb8a72bef791d/docs/experiments/Current_Anchor.md)
