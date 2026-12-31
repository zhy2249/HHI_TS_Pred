# ATG5 形式化复核工程

本目录是独立 Lake 工程。使用 Lean 4.36.0，mathlib 和传递依赖固定在 `lake-manifest.json`。从本目录运行

```bash
lake exe cache get Mathlib.Analysis.SpecialFunctions.Log.Basic Mathlib.Data.Nat.Choose.Central Mathlib.Tactic.Linarith Mathlib.Tactic.Ring Mathlib.Tactic.FieldSimp Mathlib.Tactic.Positivity Mathlib.Tactic.NormNum
lake build ATG5
lake env lean Audit.lean
```

依赖已准备好时可以跳过第一步。首次下载需要网络。`ATG5.lean` 总入口导入五个模块。`Audit.lean` 列出全部公开定理的公理依赖。完整资料包的 `scripts/atg_e5/recheck.py` 自动核对名单，具体覆盖范围见复核卷。
