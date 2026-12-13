# TS_pred 理论推导

在 WSL 终端中打开本目录。Lean 和 mathlib 固定为 v4.36.0，Lake 用 `lake-manifest.json` 锁定具体依赖提交。

```bash
cd /home/zhy/HHI/HHI_TS_pred/lean
source ~/.elan/env
lake build
code .
```

在 VS Code 中打开 `TSPred/Remap.lean`，将光标放在 `decode_encode` 的证明内，可在 Lean Infoview 中查看目标。新建推导文件时，放在 `TSPred/` 下，并在顶层 `TSPred.lean` 添加相应的 `import`，即可随 `lake build` 一起检查。

## 从 Current 的幅值映射开始

[Remap.lean](TSPred/Remap.lean) 对应 [ContextModelling.h](../source/Lib/CommonLib/ContextModelling.h) 的 `deriveModCoeff` 和 `decDeriveModCoeff`。核对版本为 `HHI_TS_pred@c7ac9afb53053f97cea80a884ef19609c63b78b7`。范围为 BDPCM 关闭、`protect = 0` 的幅值映射。绝对值用自然数表示，预测回退在进入映射前由 `currentPredictor` 求两个邻居的最大幅值。定理对任意给定的自然数预测值成立，编解码两端须使用同一个值。

例如两个邻居为 −3 和 2，Current 取预测值 3，输入幅值 0、1、2、3、4 依次映为 0、2、3、1、4。`decode_encode` 和 `encode_decode` 分别证明两个复合方向都是恒等映射，包含预测值为零的情形。

[Cost.lean](TSPred/Cost.lean) 提供固定码长表上的直方图成本。给定每个幅值的出现次数和每个输出符号的成本，`histogramCost` 计算映射后的加权总成本。`histogramCost_zero_predictor` 证明预测值为零时，总成本等于直接按输入幅值查表。除以非零样本总数即可得到该模型的平均成本。实际 CABAC 的上下文更新和语法路径需要单独建模。

## 数学库缓存

当前证明所用的模块可以单独下载预编译缓存。更换机器或在新文件中增加 mathlib 导入时，从本目录执行以下命令，把模块名换成实际导入的模块。

```bash
lake exe cache get Mathlib.Algebra.BigOperators.Group.Finset.Basic
lake build
```
