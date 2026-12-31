# TQ9 的 Lean 证明

已经用 Lean 4.36.0 核验，共 58 条定理，仅依赖 Std。进入解压后的 TQ9 目录执行以下命令。若直接使用对应版本而没有 elan，也可用该版本的 lean 分别检查四个文件。

```sh
sha256sum -c SHA256SUMS
sh lab/check.sh
```

State.lean 给出状态最小性、末端读出和跳零规则。Label.lean 对照状态编号、索引、候选数和插值整式。Envelope.lean 证明门限、位移与误差符号的关系。Price.lean 给出可替换后缀、Bellman 递推、复核收益和预算不等式。proofs.log 是完整检查输出。每条结论打印所用公理，未使用 sorry 或 native_decide。

没有形式化完整 HHI、价格模型贴近程度、实际熵码长度、BD-rate、硬件代价或执行时间。各定理前提需结合报告逐项解释。
