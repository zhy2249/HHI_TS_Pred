# E6-A1 研究资料与复核入口

先阅读 [合卷 PDF](PDF/E6_A1.pdf) 和 [专项索引](docs/experiments/atg_e6_a1/README.md)。[候选算法](PDF/07_candidates.pdf)列出五种尚未集成的设计。E5 的基础报告与证明作为交叉引用资料保留，内容未改。原论文通过文献卷的链接定位。

## 1　检查完整性和复算纯数学部分

在包含本文件的目录执行。需要 Python 3.10 或以上。有限计算只使用标准库。

```bash
sha256sum --check SHA256SUMS
python3 scripts/atg_e6_a1/recheck.py --no-lean
```

## 2　机器证明

需预装 elan。第一次获取工具链及 mathlib 需要网络与数 GB 本地空间。已具备对应缓存时省去工具链安装和 `--get-cache`。独立工程也可按 [Lean 说明](lean/ATG6A1/README.md)单独重建。

```bash
elan toolchain install leanprover/lean4:v4.36.0
python3 scripts/atg_e6_a1/recheck.py --get-cache
```

## 3　可选的离线轨迹复核

使用 [离线核对方案](docs/experiments/atg_e6_a1/trace_plan.md) 所指定的 E4 Current 档案。提供的目录须包含 `ctx.txt` 和 `windows`，其中有表内的五对 `.ev` 与 `.rbsp`。脚本在计算前核对 `reference.json` 的原始文件指纹，不启动任何视频程序。未提供归档时，程序明确跳过旧子流核对。资料包不含原视频、码流或原始轨迹。

```bash
python3 scripts/atg_e6_a1/recheck.py --archive /path/to/atg_e4_20261214
```

## 4　可选的 PDF 生成

建议在虚拟环境内安装排版依赖。使用 Noto Sans CJK SC 字体，可用环境变量 `ATG_FONT_DIR` 指定字体目录。若不需要 Lean，可与 `--no-lean` 合用。

```bash
python3 -m pip install -r scripts/atg_e6_a1/requirements.txt
python3 scripts/atg_e6_a1/recheck.py --pdf
```

结果在 `runs/atg_e6_a1_20261215/check/`，不覆盖原始交付文件。数值检查对整数及哈希精确比较，对浮点输出使用绝对容差 $2\times10^{-7}$。排版因字体、环境及文件时间戳可以有所不同。按章节查阅证据等级，Lean 核验部分命题，未声称完整数学报告都已形式化。
