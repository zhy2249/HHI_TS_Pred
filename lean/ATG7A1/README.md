# E7-A1 数学核验工程

独立的 Lean 4.36.0 与 Lake 工程，mathlib 和传递依赖由 `lake-manifest.json` 固定。需要获取缓存时执行第一行，已有对应缓存时可直接构建。

```bash
lake exe cache get Mathlib.Analysis.SpecialFunctions.Log.Basic Mathlib.Tactic.Linarith Mathlib.Tactic.FieldSimp Mathlib.Tactic.Ring Mathlib.Tactic.Positivity Mathlib.Tactic.NormNum
lake build ATG7A1
lake env lean Audit.lean
```

四个模块分别核验格上的最大元与可更新性、分配与能量公式、整数片段表和流式布尔门。`Audit.lean` 列出所有 29 项公开命题的公理依赖。信息论和概率极限等环节仍由书面证明给出。详见复核卷的形式化边界。
