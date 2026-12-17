# Study · 数据与验算

固定原始重训练 Current。U1 有序转移、U2 区间、U3 资源分配及独立重拟合、顺序与整数动作对照。未补点。`points` 给计费位数、文件位数、总码率、Y/U/V PSNR、同点 Current、起始帧、QP 和码流 SHA-256。`curves` 为逐片四点结果，`means` 为分类和等片名汇总。`qp` 表示将四点中仅指定 QP 换为候选后的诊断，不能相加或作单点 BD-rate。`segments` 是相对 Current 的实际位差，首帧已经包含头部差。`families` 是区间对数价格差，正值表示节省，不能当作精确文件位数。索引 `catalog.json` 记录派生表、标识和指纹。

CE32 每片 32 帧。CE3 是 RaceHorsesC 224 和 FourPeople 512 各 3 帧。alt3 是同片 160 和 448 各 3 帧。alt32 只有 RaceHorsesC 128 的 32 帧。后两组仅看换位置表现。E9 曾观察这些位置。`integer_replay` 仅整数逆过程，`replay_decoded` 又经原生解码。`native_current` 是原始测量。全部结果都不是全帧。U3control 的 tied 对 deep，fixed 对 budget。controls 的 deep 复用已核验的同一负载，其他干预只做重放。B 独立列出 B3 和 B8。U2、U3 的 time 按同核进程 CPU 总和比汇总。direct 表直接重算同窗对比，legacy_points 源自 E9.17 的 s17_points，s17_cut 代表 36。

|查询表|数据行|
|---|---:|
|[B_curves.csv](B_curves.csv)|12|
|[B_decoded.csv](B_decoded.csv)|48|
|[B_means.csv](B_means.csv)|8|
|[B_points.csv](B_points.csv)|60|
|[U1_curves.csv](U1_curves.csv)|48|
|[U1_families.csv](U1_families.csv)|160|
|[U1_means.csv](U1_means.csv)|44|
|[U1_points.csv](U1_points.csv)|240|
|[U1_qp.csv](U1_qp.csv)|192|
|[U1_segments.csv](U1_segments.csv)|192|
|[U2_clock_ce_clock.csv](U2_clock_ce_clock.csv)|336|
|[U2_clock_ce_means.csv](U2_clock_ce_means.csv)|6|
|[U2_curves.csv](U2_curves.csv)|48|
|[U2_decoded.csv](U2_decoded.csv)|240|
|[U2_families.csv](U2_families.csv)|160|
|[U2_means.csv](U2_means.csv)|44|
|[U2_points.csv](U2_points.csv)|240|
|[U2_qp.csv](U2_qp.csv)|192|
|[U2_segments.csv](U2_segments.csv)|192|
|[U2_sizes.csv](U2_sizes.csv)|80|
|[U2_time.csv](U2_time.csv)|252|
|[U3_clock_ce_clock.csv](U3_clock_ce_clock.csv)|336|
|[U3_clock_ce_means.csv](U3_clock_ce_means.csv)|6|
|[U3_curves.csv](U3_curves.csv)|48|
|[U3_decoded.csv](U3_decoded.csv)|240|
|[U3_families.csv](U3_families.csv)|160|
|[U3_front.csv](U3_front.csv)|1833|
|[U3_means.csv](U3_means.csv)|44|
|[U3_options.csv](U3_options.csv)|100|
|[U3_points.csv](U3_points.csv)|240|
|[U3_qp.csv](U3_qp.csv)|192|
|[U3_segments.csv](U3_segments.csv)|192|
|[U3_selected.csv](U3_selected.csv)|3|
|[U3_sizes.csv](U3_sizes.csv)|80|
|[U3_time.csv](U3_time.csv)|252|
|[U3control_curves.csv](U3control_curves.csv)|24|
|[U3control_families.csv](U3control_families.csv)|80|
|[U3control_means.csv](U3control_means.csv)|22|
|[U3control_points.csv](U3control_points.csv)|144|
|[U3control_qp.csv](U3control_qp.csv)|96|
|[U3control_segments.csv](U3control_segments.csv)|96|
|[common_verified.csv](common_verified.csv)|4|
|[controls_curves.csv](controls_curves.csv)|35|
|[controls_means.csv](controls_means.csv)|15|
|[controls_points.csv](controls_points.csv)|168|
|[controls_qp.csv](controls_qp.csv)|140|
|[controls_segments.csv](controls_segments.csv)|140|
|[controls_support.csv](controls_support.csv)|560|
|[direct.csv](direct.csv)|48|
|[direct_titles.csv](direct_titles.csv)|112|
|[legacy_points.csv](legacy_points.csv)|84|
|[memory.csv](memory.csv)|7|
|[raw_qp.csv](raw_qp.csv)|16|
