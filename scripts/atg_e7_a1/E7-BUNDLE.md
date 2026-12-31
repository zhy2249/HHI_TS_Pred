# E7-A1　专项资料与复核说明

从 [37 页合卷](PDF/E7_A1.pdf) 或 [专题索引](docs/experiments/atg_e7_a1/README.md) 开始阅读。[候选方案](PDF/09_candidates.pdf)单列五个选项。E5、E6-A1 的交叉引用文档一并保留。没有附带视频、码流、原始事件、第三方编译缓存或编解码器实现。

## 1　完整性和数学计算

在包含本文件的根目录运行，Python 3.10 或以上即可完成有限数学核对。

```bash
sha256sum --check SHA256SUMS
python3 scripts/atg_e7_a1/recheck.py --no-lean
```

## 2　Lean

已安装 elan 时，可以按以下方式准备固定的 Lean 工具链，取得 mathlib 缓存并复核。首次准备需要网络与数 GB 存储，已有对应版本时可以直接运行最后一行并省略 `--get-cache`。也可单独复制 [Lean 工程](lean/ATG7A1/README.md)。

```bash
elan toolchain install leanprover/lean4:v4.36.0
python3 scripts/atg_e7_a1/recheck.py --get-cache
```

## 3　可选旧轨迹核验

在 `--archive` 后提供本机既有 E4 归档根目录。其中需有 `ctx.txt` 及 `windows/<归档名>/0.ev` 与 `0.rbsp`。脚本只读预先指定的三条记录，先核对派生表中的 SHA-256，再拟合、锁定、独立重放和逆读。未指定该目录时程序明确跳过此项。程序不会启动视频编解码器。

```bash
python3 scripts/atg_e7_a1/recheck.py --archive /path/to/atg_e4_20261214
```

## 4　可选 PDF 生成

在 Python 虚拟环境安装固定排版依赖，准备 Noto Sans CJK SC 字体，或通过环境变量 `ATG_FONT_DIR` 指定相应字体目录。

```bash
python3 -m pip install -r scripts/atg_e7_a1/requirements.txt
python3 scripts/atg_e7_a1/recheck.py --pdf
```

选项可组合。核对日志、数值输出及可选的重排 PDF 均在 `runs/atg_e7_a1_20261215/check/`。浮点列以绝对容差 $2\times10^{-7}$ 比较，整数与哈希精确比较。不同字体或生成时间可能导致文件字节不同。当前交付仅包含候选算法说明和验证程序。
