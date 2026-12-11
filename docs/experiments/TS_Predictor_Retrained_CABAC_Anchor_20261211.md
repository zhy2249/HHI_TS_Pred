# 重训练 CABAC 基线与关闭 TS 实验时的码流验收

2026-12-11，从修复版 TS 分支的 `0770d014ab8a86322d9021fbba8858441701eb43` 建立 `codex/ts-predictor-retrained-cabac`，源码提交为 `e25ebd60e3df3680aa1dcb394b9f1078ea0d84da`。独立参考来自用户提供的完整归档 `source_HHI_Next10_BugFix_retrainCABAC.zip`，SHA256 为 `e2fdb49ae52aca75b1f9973ef2ff2758db78ad2bc65959243887a55dd9986f36`。

四个真实视频短前缀共 14 帧，上传版、分支默认 Current、TS 总宏关闭三种编码器的输出均逐字节一致。AI、低延迟 B 和随机接入的交叉解码均通过。额外的低延迟 P 样本中，上传版自身解码和分支解码均在首个 P 图像报错。

## 导入范围

归档的 323 个文件通过 ZIP CRC 和解压后逐文件字节校验。对照 12 月 1 日的独立基线 `HHI_baseline_fixed_2@57cff82d05657681e6ea644447fcb8a72bef791d`，19 个文件含源码改动，另外 304 个文件内容相同。上次截断的 `AlfFixedFilters.h`、`RomLFNST.cpp`、`RomMIPFilters.h`、`RomNSPT.h`、`RomPDPFilters.h` 在新归档中均为完整基线文件。本次从新归档原样构建参考程序。

- `Contexts.inl` 新增 170 处 `CABAC_RETRAINED_INIT` 条件选择，共涉及 3,400 行初始化数据。上传版与本分支的该文件逐字节相同。选择旧表分支可逐字节还原父分支的表文件。
- `TypeDef.h` 沿用上传版的 `CABAC_RETRAINED_INIT=1`。仿射运动估计的 MVP 状态修正、BCW/AMVR 比特估计修正、依赖量化的常规 bin 预算修正和 BDOF 共享计算都采用上传版的开启值。另有 MTS/CBF 判断、LFCCCM 参考元数据和 SIMD 插值等修正。TRMVF、FAST_TM、OBMC_DEC_OPT 三个可选开关沿用上传版的 0。
- 以独立基线为共同祖先，将上述差异三方合入已有 TS 工程。四个文件的五处文本重叠涉及空白、宏占位注释和一个函数声明的对齐。TS 实验注册、模式编号和选择入口沿用父分支。

## 验证的构建

先独立编译上传源码的 EncoderApp、DecoderApp，再修改项目源码并构建两种 TS 版本。三者均为 Linux x86_64、GCC 11.4.0、CMake 3.22.1、Release、LTO 关闭。通过各自真实的编译参数预处理 `Contexts.cpp`，三者的全部 176 处上下文表注册一致，表内容的预处理摘要为 `12f53bfb77c483bf6f04ddc436f49f8ae7b759cbf5c295af731df318cd830f9c`。

| 构建 | 实际选择 |
|---|---|
| 上传版 | 独立源码使用自身默认值，构建框架取自上述独立基线 |
| 分支默认 | `JVET_BJUT_TS_FIXED_PREDICTOR=1`，固定、条件及 R2～R15 的实验模式均为 0；编解码启动日志均显示 `current` 和 `TypeDef.h default` |
| 分支总宏关闭 | 单独副本中只把 `JVET_BJUT_TS_FIXED_PREDICTOR` 从 1 调为 0，重新编译两端 |

每组测试清除 `TS_*` 环境覆盖，三者使用相同的本项目配置和 YUV 输入，时域抽样率为 1。验证器逐字节比较完整码流，逐 POC 比较顺序、slice 类型、编码 bits、十六进制 Y/U/V PSNR、三分量重建 MD5，并让两个工程版本的解码器互读对方码流，逐帧核对 decoded-picture-hash SEI。

## 实测结果

采用 nx2High 配置、8-bit 4:2:0 输入、10-bit 内部位深。RA 同时加载 Class D 的随机接入配置。每组的三个编码器均得到下表中的同一码流及相同的逐帧 RD。

| 配置 | 序列 | 名义 QP | POC 顺序 | 字节 | 解码校验 |
|---|---|---:|---|---:|---|
| AI | BasketballDrill | 22 | 0 | 40,468 | 每方向 1/1 帧通过 |
| LB | BasketballPass | 27 | 0, 1, 2, 3, 4 | 10,094 | 每方向 5/5 帧通过 |
| RA | RaceHorses | 32 | 0, 4, 2, 1, 3 | 12,179 | 每方向 5/5 帧通过 |
| 低延迟 P（LP） | BlowingBubbles | 37 | 0, 1, 2 | 4,819 | I 图像通过，首个 P 图像解码失败 |

AI/LB/RA 三组在四个交叉方向上合计通过 **44/44** 次逐帧 SEI 校验。重复编码后四组均复现同一码流。与 12 月 1 日基线相同输入和参数下的 40,679、10,053、12,228 字节相比，前三条新码流都已改变。后续闭环 BD-rate 对照应使用重训练版本的 Current。旧实验继续使用各自登记时的参考。[三套二进制、输入、配置、码流 SHA256 及逐 POC 记录](results/retrained_cabac_anchor_20261211.json)

### 低延迟 P 的独立复核

相同输入下，三个 EncoderApp 的 4,819 字节完整码流 SHA256 均为 `97f746d2606ca1b323c0d7dc49c8da6c0430336e6e32e66514c9ddea56986f7a`。将三条码流分别交给三个 DecoderApp，九种组合全部通过 POC 0 的 MD5，随后在首个 P 图像的 `CABACReader::coding_tree` 报 `Got an invalid split!`，退出码为 1。上传版解码自己的码流也复现。

单独将 `TempCabacInit` 从 1 改为 0 后，三个编码器仍输出逐字节相同的码流，三者各自解码仍在同处失败。另用 12 月 1 日已登记的独立参考程序在原配置下自编自解，也复现同一错误。此结果确认该样本的解码问题早于本次合入；根因仍待定位。以上验证只覆盖表中短前缀。[上一版参考程序身份](TS_Predictor_Fixed_Anchor_20261201.md)

## 复验

验收后已清理项目内上传 ZIP、两次解压目录和临时参考源码。本机保留了参与验收的三套程序。从仓库根目录运行以下命令可核对 AI/LB/RA 码流并做交叉解码。视频目录下应有 `classC/` 和 `classD/`。使用 `--cases LP --encoding-only` 可单独复核 P 配置的编码一致性。使用 `--cases LP` 会执行严格解码校验并返回非零，含独立参考的自解结果。

```bash
b=build/retrained-cabac-20261211-verified
python3 -B scripts/check_bugfix_anchor.py \
  --reference-bin "$b/reference-bin" --ts-bin "$b/current/bin" --compiled-out-bin "$b/off-bin" \
  --cases AI LB RA --jobs 8 --videos "${VIDEO_DIR:-$HOME/videos}" \
  --out runs/retrained_cabac_anchor_20261211
```

从源码重建时，从本分支仓库根目录执行。下列命令使用一个新的临时构建目录和另外保存的正确 ZIP。

```bash
set -euo pipefail
archive=/path/to/source_HHI_Next10_BugFix_retrainCABAC.zip
baseline=../HHI_baseline_fixed_2
work=$(mktemp -d)
mkdir -p "$work/ref-project" "$work/off-project"
printf '%s  %s\n' e2fdb49ae52aca75b1f9973ef2ff2758db78ad2bc65959243887a55dd9986f36 "$archive" | sha256sum -c -
python3 -m zipfile -e "$archive" "$work"
git -C "$baseline" archive 57cff82d05657681e6ea644447fcb8a72bef791d CMakeLists.txt cmake thirdparty \
  | tar -xf - -C "$work/ref-project"
ln -s "$work/source_HHI_Next10_BugFix_retrainCABAC" "$work/ref-project/source"
cmake -S "$work/ref-project" -B "$work/ref-build" -DCMAKE_BUILD_TYPE=Release \
  -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=ON
cmake --build "$work/ref-build" --target EncoderApp DecoderApp --parallel 6

cmake -S . -B "$work/current" -DCMAKE_BUILD_TYPE=Release \
  -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF
cmake --build "$work/current" --target EncoderApp DecoderApp --parallel 6
git archive HEAD CMakeLists.txt cmake thirdparty scripts source | tar -xf - -C "$work/off-project"
sed -i -E '/^#define JVET_BJUT_TS_FIXED_PREDICTOR[[:space:]]+1$/s/1$/0/' \
  "$work/off-project/source/Lib/CommonLib/TypeDef.h"
grep -Eq '^#define JVET_BJUT_TS_FIXED_PREDICTOR[[:space:]]+0$' "$work/off-project/source/Lib/CommonLib/TypeDef.h"
cmake -S "$work/off-project" -B "$work/off" -DCMAKE_BUILD_TYPE=Release \
  -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF
cmake --build "$work/off" --target EncoderApp DecoderApp --parallel 6
python3 -B scripts/check_bugfix_anchor.py --reference-bin "$work/ref-project/bin/release" \
  --ts-bin "$work/current/bin" --compiled-out-bin "$work/off/bin" --cases AI LB RA \
  --jobs 8 --videos "${VIDEO_DIR:-$HOME/videos}" --out runs/retrained_cabac_anchor_20261211
```
