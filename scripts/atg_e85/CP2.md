# CP2　E85-S 追加候选

本包从冻结的 CP1 工程派生，另行编译。默认请求 S。保留 B 和 H 的解码能力。请勿覆盖原工程或 CP1 的构建目录。本文用到的 s-streams 来自本轮本机输入包，置于 HHI 同级。

```bash
set -euo pipefail
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet CP2-SHA256SUMS
make -j
p=../s-streams/lowdelay_RaceHorsesC_s224_f3_q37
for m in 0 5 7 8 9; do
  bin/release/DecoderApp -b "$p/v$m.bin" -o "cp2-$m.yuv" > "cp2-$m.log" 2>&1
  grep -c '(OK)' "cp2-$m.log"
  cmp cp2-0.yuv "cp2-$m.yuv"
done
```

`source/Lib/CommonLib/Atg85Config.h` 中 `JVET_BJUT_ATG_E85` 默认 3。0 关闭新模型，1、2、3 分别默认 B、H、S。可只设 `HHI_ATG_E85=3` 显式请求 S。确认 `revision=CP2`、profile 3、SPS 模式 9，标记 0xe853。没有逐块自适应选择标志。旧 CP1 程序不接受 S 码流。恢复无标记 Current 时只设 `HHI_ATG_E81=0`。

用原始 YUV 单独复核 S 的实测点。视频按工程的标准路径和名称准备。

```bash
export YUV_DIR="$HOME/videos"
t=scripts/atg_e85
python3 "$t/point85.py" runs/cp2-check bin/release CP2 "$t/encode-case.txt" 1 9:default
cmp "$p/v9.bin" runs/cp2-check/lowdelay_RaceHorsesC_s224_f3_q37/v9/stream.bin
```

相对 CP1 的编译输入只有 Atg85Config.h 和 Atg85.h 两项变化。要从 CP1 复建本包，应在原 CP1 包目录执行 `python3 scripts/atg_e85/supplement.py . ../cp2-rebuilt`。生成器会先校验 CP1 清单，并拒绝覆盖已有目录。CP1 的 `build_law.py` 与 `check.py` 面向 CP1 源码，完整数表也请在 CP1 包复核。S 的普通解码计时单列于 `supplement_time`，已有输入均做了原生解码，只有一个新编码点。


## 文档与输入范围

本包的入口为 `START-E85.md`。研究报告在 `E85.pdf` 与 `docs/experiments/atg_e85/`，逐点数据在 `docs/experiments/results/atg_e85_20261216/`。根 README 中早期 TS 资料的外部链接只在原项目下有效，历史研究与批量测试任务不随包分发。本机输入包含 streams、s-streams 和 rd-extra。第三个目录专供补充比对。

实验 SPS 和所需模型为本工程开发版本。编码与解码都应核对标记和编译身份。使用前在空目录执行 `sha256sum -c --quiet 包文件名.zip.sha256` 并核对文件名。解压后在 HHI 内执行包清单检查。技术验证使用 Linux 和大小写敏感的文件系统。Python 复核需要该工程依赖的 Python 包。训练与论文排版环境不参与编译和正常编解码。
