# A0 · 数据与验算

固定原始重训练 Current。A0 的 18 个独立拟合与 E4.1 对照。未补点。`points` 给计费位数、文件位数、总码率、Y/U/V PSNR、同点 Current、起始帧、QP 和码流 SHA-256。`curves` 为逐片四点结果，`means` 为分类和等片名汇总。`qp` 表示将四点中仅指定 QP 换为候选后的诊断，不能相加或作单点 BD-rate。`segments` 是相对 Current 的实际位差，首帧已经包含头部差。`families` 是区间对数价格差，正值表示节省，不能当作精确文件位数。索引 `catalog.json` 记录派生表、标识和指纹。

CE32 每片 32 帧。CE3 是 RaceHorsesC 224 和 FourPeople 512 各 3 帧。alt3 是同片 160 和 448 各 3 帧。alt32 只有 RaceHorsesC 128 的 32 帧。后两组仅看换位置表现。E9 曾观察这些位置。`integer_replay` 仅整数逆过程，`replay_decoded` 又经原生解码。`native_current` 是原始测量。全部结果都不是全帧。E4.1 沿用冻结旧表，原生解码校验逐帧 MD5。A0 另比对完整 YUV 的 SHA-256。`cases.csv` 列原始素材的起点和基准码流，`fixed.json` 记录拟合列及约束，`weights.json` 与 `program_identity.json` 固定模型和构建身份。`interaction.csv` 采用报告中的同组四项对照。

2026-12-26 · [九项单独对 Current 的原范围和同窗复核](A0_standalone_review.csv)。每项四行，含 Class C、Class E、七片等权和 BQMall、Johnny 两片等权。原逐点、逐 QP、分量曲线与解码记录不变。

[逐族费用复核](A0_family_screen.csv) · [口径](../../../atg_e10_mixed/family_screen.md)。180 个单族格加 9 行划分合计，active 为 0 时价格留空。正值表示费用节省。

|查询表|数据行|
|---|---:|
|[A0_curves.csv](A0_curves.csv)|216|
|[A0_decoded.csv](A0_decoded.csv)|589|
|[A0_families.csv](A0_families.csv)|720|
|[A0_means.csv](A0_means.csv)|198|
|[A0_points.csv](A0_points.csv)|912|
|[A0_qp.csv](A0_qp.csv)|864|
|[A0_segments.csv](A0_segments.csv)|864|
|[cases.csv](cases.csv)|69|
|[clock_base_clock.csv](clock_base_clock.csv)|112|
|[clock_base_means.csv](clock_base_means.csv)|14|
|[fit_coverage.csv](fit_coverage.csv)|20|
|[history_curves.csv](history_curves.csv)|12|
|[history_decoded.csv](history_decoded.csv)|48|
|[history_means.csv](history_means.csv)|11|
|[history_points.csv](history_points.csv)|96|
|[history_qp.csv](history_qp.csv)|48|
|[history_segments.csv](history_segments.csv)|48|
|[interaction.csv](interaction.csv)|9|
|[sizes.csv](sizes.csv)|360|
