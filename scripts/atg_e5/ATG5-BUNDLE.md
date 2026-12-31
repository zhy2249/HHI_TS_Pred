# 可逐级遗忘的信息表示　完整研究资料

2026-12-15 · 第五阶段 · 中文研究稿

先打开 [PDF/ATG5.pdf](PDF/ATG5.pdf)。第 2 页是分卷目录、互补任务和三阶差距图。各分卷 PDF 位于同一目录。文字、详细证明、文献链接与数值表位于 [docs/experiments/atg_e5](docs/experiments/atg_e5/README.md)。

本资料包不含视频、编码器工程、编解码运行结果或第三方依赖缓存。独立的 Lean 工程位于 [lean/ATG5](lean/ATG5/README.md)。数学验证、绘图和排版程序位于 `scripts/atg_e5`。使用 Python 3.10 或以上。先在本目录检查原始文件完整性和数学计算。

```bash
sha256sum -c SHA256SUMS
python3 scripts/atg_e5/recheck.py --numbers-only
```

需要在全新环境复核形式化证明时，安装 Lean 工具链管理器 elan 并执行以下命令。首次获取依赖需要网络和数 GB 可用空间。

```bash
elan toolchain install leanprover/lean4:v4.36.0
python3 scripts/atg_e5/recheck.py --get-cache
```

若本地已有对应工具链及固定版本的 mathlib 缓存，运行 `python3 scripts/atg_e5/recheck.py` 即可。重排 PDF 的可选步骤见 [复核卷](docs/experiments/atg_e5/06_verification.md)。校验清单只针对原始包内文件，新增的核验输出位于 `runs/`，不覆盖原报告。

论文中的书面证明与 Lean 的机器检查分别列明。一般三阶定律、完整的算术提取定理和全部信息论环节尚未端到端形式化。研究独立完成了列明的推导，未确认学术首创性。
