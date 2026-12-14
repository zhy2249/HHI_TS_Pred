# ATG-E4 可复算明细

2026-12-14　[理论](../../ATG_E4_Theory_20261214.md) · [HHI 实施和样本范围](../../ATG_E4_HHI_20261214.md)

[首批 18 个主面板点的快照](pilot18/README.md)包含 11 个筛查复用点和 7 个新增点，单独保存。

[B 位置 28 点首轮完整快照](panel_B/README.md)覆盖七条序列，含 11 个复用点和 17 个新点。被中断的试验在成功恢复或重测后才登记。首次不齐全与本次完整的子集都按原样保留。

## 时间数据

[编码汇总](encode_timing.csv)、[编码四次一组](encode_blocks.csv)、[逐次编码](encode_individual.csv)和[解码汇总](decode_timing.csv)、[解码四次一组](decode_blocks.csv)、[逐次解码](decode_individual.csv)使用 CPU 秒。耗时变化用百分数。单独的[整数写入时间](emission_time.csv)使用毫秒和每个常规位的纳秒数，不和整机时间混合。

## 登记状态

目前逐点清单 132 项。其中文件重放 130 项，原生双编码对照 2 项。筛查组四个 QP 齐全的两条短窗与拟合集齐全的两条短窗分别积分。单点快检、重复长度和不齐全的序列不参加这两组均值。D 类不并入 C/E。主面板 56 个位置与 QP 的配对点另按系统报告第 4 节执行。

|文件|单位和口径|
|---|---|
|[points.csv](points.csv)|两端总码率 kbps、Y/U/V PSNR dB、起点标识、QP、文件位数、来源和指纹。archive 采用档案子目录，新测用本轮运行相对路径|
|[curves.csv](curves.csv) · [average.csv](average.csv)|逐序列四点积分和同组序列均值，百分数。HHI 与含 SEI 的 all_bytes 分列|
|[single_qp.csv](single_qp.csv)|四点曲线只替换目标 QP 的诊断，百分数|
|[flow.csv](flow.csv) · [pooled.csv](pooled.csv)|常规位、旁路位、MPS 翻转数、实际码长逐项差和按位数合并结果|
|[J.csv](J.csv) · [J_pooled.csv](J_pooled.csv)|有原生 CTU 日志的点。Jsearch 为选中树的搜索费用，dJactual 是最终输出的帧级价格差，weightedRatePct 的分母只含率项|
|[training.csv](training.csv)|不同历史信息、逐级累计理想节省百分数、单级保留项数和表指纹|
|[ablation.csv](ablation.csv) · [contributions.csv](contributions.csv)|固定表删除不同读出后的节省和按所有加入顺序均分的边际贡献，均以位计。source 和 target 交叉，不能相加|
|[separation.csv](separation.csv)|读出投影计数，单位为候选数|
|[retention.csv](retention.csv) · [dual.csv](dual.csv)|嵌套容量、载荷、估价上下界。含 24q15 的列需除以 24 × 32768 才是位|
|[transfer.csv](transfer.csv) · [certificate.csv](certificate.csv)|16 条阶段曲线的分量权重、每 QP 对总 6:1:1 的贡献、负权质量和重算差，单位为百分点。has_price 为假时用实际比特差，未重建不存在的价格记录|
|[native_replay.csv](native_replay.csv)|直接调用 HHI 两套 BinEncoder 库，对 132 个配对输入的原始与候选载荷分别比较完整字节|
|[validation.csv](validation.csv)|已有 64、96 或 160 帧的前缀回测，含中间长度，百分数和百分点。按最长端点计算误差时同一条源记录只取一次|

## 状态和完整性

- fit 是拟合，screen 是开发筛查，aux 含重叠及不同长度辅助点。offcenter、LB32、RA33 为 D 类校验。case 中 s 是源位置，q 是 QP，f 或 p 为帧数或前缀。partial 为历史前缀，按可核对的逐帧位数、帧率和十六进制 PSNR 计算，不填缺失点。
- 两端的 status 使用项目积分函数约定。位数来自实际字节。仅 native_pair 为真时才有两次原生搜索。固定语法重放要求原子流逐字节一致、新流用真实解码器恢复、状态事件及三分量校验全部通过。
- 位数差、J 差、BD-rate 以候选减 Current 为正负约定。saved、gained 和归因按节省为正。rho 和 kappa 是有利量除以不利量，分母为零记 inf。pooledPct 为位数相加后的变化率。每条完整四点曲线由项目积分函数和工作簿等价公式分别计算。
- 宏关闭、深度 0 及冻结表版本的启动语义见系统报告。只恢复完成的检查点，跨恢复计时不参加开销结论。旧的长任务没有完整曲线，不作正式数值登记。
