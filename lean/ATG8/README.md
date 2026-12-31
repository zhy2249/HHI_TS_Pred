# ATG8 数学核验

本目录是独立 Lean 4.36.0 工程。依赖版本由 `lake-manifest.json` 固定。首次准备需可访问已声明的依赖仓库，可按以下顺序执行。

```bash
lake exe cache get Mathlib.Analysis.SpecialFunctions.Log.Basic Mathlib.Tactic.Linarith Mathlib.Tactic.NormNum Mathlib.Tactic.Ring Mathlib.Tactic.Positivity Mathlib.Tactic.FieldSimp
lake build ATG8
lake env lean Audit.lean
```

已有对应 mathlib 缓存时可跳过首行。Witness 直接证明稀疏消元和标签下界，Discrete 证明两域支付条件下的指数标签数，Transfer 涵盖对偶与价格中的有限步骤。17 个公开命题的具体边界见第 9 卷。
