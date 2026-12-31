# E6-A1 形式化核验

本目录是独立的 Lake 工程。要求 Lean 4.36.0，mathlib 和传递依赖已在 `lake-manifest.json` 中固定。首次下载依赖需网络。已有 mathlib 缓存时可省略第一步。

```bash
lake exe cache get Mathlib.Data.Nat.Basic Mathlib.Analysis.SpecialFunctions.Log.Basic Mathlib.Tactic.Linarith Mathlib.Tactic.NormNum Mathlib.Tactic.Ring Mathlib.Tactic.Positivity
lake build ATG6A1
lake env lean Audit.lean
```

`Range` 核验整数宽度、闭合及字节价格。`Path` 用四种合法自由输入动作构造累计差任意大的共同后缀。`Prices` 核验组合价格、斜率链和 Hamming 例子的严格不等式。`Rectangle` 以三角子式给出的秩约束为假设，验证面积阈值下的整数错误代价。共 33 项公开命题，范围见复核卷。其余结论以书面证明为准。
