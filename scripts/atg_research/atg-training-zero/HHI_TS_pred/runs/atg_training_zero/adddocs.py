from trees import *
t=H/'source/App/CabacModelTraining'
f=t/'README.md'
s=f.read_text().replace('# CabacModelTraining\n','# CabacModelTraining Z1\n',1).replace('做整数权值微调。','提供从零训练与原版整数微调。').replace('标签不参与预测和模型选择。','标签不参与预测。在从零训练显式使用 --balance-labels 时，标签决定训练样本的配平分组。').replace('- export 和 fit 从','- export 和不带 --from-zero 的 fit 从').replace('## 3. 微调和导出','## 3. 原版微调和导出')
s=s.split('## 6. 固定结构从零训练')[0].rstrip()+r'''

## 6. 固定结构从零训练

保留组 1、2、3 的 151、286、354 张表及所有地址、门控、偏置、缩放、映射和状态更新。只重训表内权值。组 3 中 292 张表用 4 位存储，另有 62 张 8 位表。选组宏、正式编解码器、码流标识规则和默认冻结权值沿用 v1。输出文件首行的 v1 是可回读格式标记。

按第 2 节准备同组轨迹。以下从 HHI 根目录运行。使用 --require-valid 需有 valid 行。

```bash
python3 source/App/CabacModelTraining/check_zero.py --bin bin/release
bin/release/CabacModelTraining zero --group 3 --out sample3/neutral.inl
bin/release/CabacModelTraining fit --from-zero --group 3 \
  --manifest sample3/manifest.tsv --balance-labels --require-valid \
  --passes 6 --ridge 2 --smooth 180 --integer-passes 1 \
  --out sample3/trained.inl
bin/release/CabacModelTraining evaluate --group 3 --manifest sample3/manifest.tsv
bin/release/CabacModelTraining evaluate --group 3 --manifest sample3/manifest.tsv \
  --initial sample3/trained.inl
```

- zero 直接导出指定组的静态零分表。fit --from-zero 先将选中组清零，--initial 只给另外两组供值，未指定时另外两组保留内置权值。训练时以 Current 区间行、真值、命中地址及固定结构为输入，忽略采集模型的预测行。保留组号、轨迹版本、校验和及 Current 子流字节校验。evaluate 仍核对采集时的原始行，建议用采集时同版本、同权值的训练器评价导出的候选。
- 8 位有符号表初值为 0。4 位表带固定偏置，逐字节填 0 会造成错误初值。ZeroLayout.inc 从 E10Models.inl 的表步长与截距导出。动态规划为每张表选常量，使每条可达表路径的总静态分数都为 0。W1 在线反馈保留。因此零分对照不等同于关闭 E10。结构变动后请重新核对布局并运行 check_zero.py。
- 默认 6 轮连续求解，1 轮整数细化。--passes 0 仅输出零分表。--integer-passes 可取 0～8。--ridge 默认为 2 且至少 1e-6，控制向零收缩。--smooth 默认为 180，控制地址中仅一位不同的表项之间的平滑，0 表示取消。--max-updates 和 --min-count 仅供原版微调。两个训练模式的 ridge 量纲不同。
- --balance-labels 默认关闭。打开后只处理 train 行，先用该片命中数 n 的 clamp(sqrt(400000/n),0.4,3) 乘清单权重，再将每一标签的加权命中总量配为相同，所有标签总量等于原始命中数总和。输出按 14 位有效数字固定。混合训练请按配置复用 LB、RA 两个标签。已手工配平的清单勿再次配平。valid 和 test 权重始终按清单。
- 按输入标识排序，整张表联合更新相邻单元。连续代理使用带正则项的二元对数损失，投影回整数后用真实整数区间与反馈重放，训练集加权移位总数严格降低且载荷字节数不增才保留。W1 的反馈由候选自己重算。--require-valid 在从零训练时与该组静态零分模型比较，不能保证恢复原有收益。冻结候选后需同条件对比 Current、原始表和重训表，计入实际头部费用。
- 从零求解会在内存中缓存训练命中事件。大数据集请先用小样本估计内存。固定编译环境与输入可复跑，浮点求解不承诺跨编译器或跨架构逐字节一致。未选组和正式解码端均不承担训练计算。

将三组新权值汇总为同一文件时，先为每组准备相应采集器产生的独立清单，然后按下列方式串接。在新工程副本中按第 4 节安装最后一份文件。

```bash
bin/release/CabacModelTraining fit --from-zero --balance-labels --group 1 \
  --manifest sample1/manifest.tsv --out first.inl
bin/release/CabacModelTraining fit --from-zero --balance-labels --group 2 \
  --manifest sample2/manifest.tsv --initial first.inl --out second.inl
bin/release/CabacModelTraining fit --from-zero --balance-labels --group 3 \
  --manifest sample3/manifest.tsv --initial second.inl --out all.inl
bin/release/CabacModelTraining inspect --initial all.inl
```
'''
synced(f,s)
p=t/'check.py'
s=p.read_text()
if 'neutral.inl' not in s:
 s=s.replace('        # A non-matching group,', '''        neutral, cold, repeat = (folder / s for s in ("neutral.inl", "cold.inl", "repeat.inl"))
        call([train, "zero", "--group", str(args.group), "--out", neutral])
        cmd = [train, "fit", "--from-zero", "--balance-labels", *settings]
        call([*cmd, "--passes", "0", "--out", cold])
        if cold.read_bytes() != neutral.read_bytes():
            raise RuntimeError("zero-pass from-zero fit changed neutral weights")
        fitted = folder / "fitted.inl"
        call([*cmd, "--out", fitted])
        manifest.write_text("train\\tRA\\t1\\tra.cmt\\ntrain\\tLB\\t1\\tlb.cmt\\n")
        call([*cmd, "--initial", learned, "--out", repeat])
        if fitted.read_bytes() != repeat.read_bytes():
            raise RuntimeError("from-zero depends on initial weights or manifest order")
        for flags in (["--min-count", "2"], ["--smooth", "-1"], ["--ridge", "0"], ["--require-valid"]):
            call([*cmd, *flags, "--out", folder / "invalid.inl"], False)
        # A non-matching group,''')
 synced(p,s)
