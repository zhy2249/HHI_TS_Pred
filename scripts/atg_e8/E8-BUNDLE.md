# E8 独立核验包

优先阅读 [合卷 PDF](PDF/E8.pdf)、[实证卷](PDF/06_evidence.pdf) 和 [专题索引](docs/experiments/atg_e8/README.md)。研究稿的原始数据路径以 E4 归档和冻结清单为准。前期文档节选保留在相同相对位置，便于核查直接引用。

## 1　不依赖视频、编解码程序或原工作树

在有本文件的目录，使用 Python 3.10 或以上执行下列命令。检查文件身份、小型数学构造、表格、紧凑参数、整数价格和合并比例。

```bash
sha256sum --check SHA256SUMS
python3 scripts/atg_e8/recheck.py --no-lean
```

## 2　Lean 与 PDF

安装 elan 后，可以用固定的 Lean 工具链和 mathlib 复核 17 项形式化命题。首次准备需要网络和数 GB 可用空间。已有对应的依赖缓存时省略 `--get-cache`。也可以单独复制 [Lean 工程](lean/ATG8/README.md)。

```bash
elan toolchain install leanprover/lean4:v4.36.0
python3 scripts/atg_e8/recheck.py --get-cache
```

重排 PDF 需要 Noto Sans CJK SC，非系统字体目录由 `ATG_FONT_DIR` 指定。可在虚拟环境安装随包依赖。PDF 生成日期和字体环境可能影响文件字节。

```bash
python3 -m pip install -r scripts/atg_e8/requirements.txt
python3 scripts/atg_e8/recheck.py --pdf
```

轻量复核不会启动编解码程序。结果保存在 `runs/atg_e8_20261215/check/`，不覆盖原有资料。

## 3　可选的完整旧轨迹复算

`reproduce.py` 是独立的、有实际短前缀解码行为的入口。未指定下列归档时不要调用。它会构建观察用读取器、处理原实验列明的点、重写固定事件载荷、解码并核对 MD5 与 15 份派生表。它不会编码原视频或提交集群任务。原视频、原始 HHI 全工程、历史码流、E4 开发树与大体积记录未打入压缩包。需要 Linux、CMake、GNU Make、GCC 11 兼容环境、Python 和 NumPy 以及可用磁盘空间。完整重新拟合对数值和源文件版本敏感，表哈希不同应报告差异。

各参数含义如下。

- `--source` 指 HHI 基础源码目录，版本为 `8c35184ad23c7bb3f9bbe4361f2eb5f7e3a49725` 或只有本轮文档差异的版本。
- `--e4` 为现有 E4 研究工作树，需含其本地 `scripts/atg_e4`、`source/Lib/CommonLib/AtgE4.h` 与表，以及 `runs/atg_e4_20261214` 下的 `windows`、`ce`、`verified`、`ctx.txt`、`split.txt` 等原档案。
- `--inbox` 为原 `decoder_speed/control` 目录，内含各拟合、开发样本的 `Current.bin`。
- `--out` 为新的空目录。可通过 `--existing-build` 复用针对同一基础源完成的无 LTO、已导出编译命令的 DecoderApp 构建目录。
- `--refit` 重新拟合本轮树。省略时复用包内表。两种方式均会重新核验原 E4 消融。

```bash
python3 -B scripts/atg_e8/reproduce.py \
  --source /path/to/HHI_TS_pred \
  --e4 /path/to/atg-e4-ce/HHI_TS_pred \
  --inbox /path/to/decoder_speed/control \
  --out /path/to/empty-e8-check --refit
```

本包 `models` 内的 `base.tbl` 来自 E4 四个冻结表，`e8.tbl` 为冻结主方法，`e8.pack` 为已核对的紧凑格式。`lock.json` 记录原始模型、主要程序与检验方案的固定哈希。诊断和后续分析不用于改动模型。旧子流需保持原有语法序列。读取器通过外部参数得到固定表，SPS 新版本只作等价费用核算，不把调试码流交给未识别该方法的普通解码器。
