# TQ17 数学核验

独立 Lean 4.36.0 与 Std。解压后进入 TQ17 目录。

```sh
sha256sum -c SHA256SUMS
sh lab/check.sh > checked.log
diff -u lean.log checked.log
```

六个文件的 57 个命题分别打印公理依赖。Receipt 包括三周期列、DQ 汇合和后缀可逆性，Pool 证明两位可加标签的独立分歧子列表可压缩到两段。Slack 对前缀余量与单比特双向连接给出证明，Channel、Design、Frontier 核对价格、交互、有限集比较和单前驱替代关系。

证明涉及有限模型，不覆盖实际 HHI 语义、实数统计或整机效率。文件不使用本机求值作证明。
