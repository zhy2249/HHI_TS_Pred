# ATG-E4 可复算明细

2026-12-15 · [理论](../../ATG_E4_Theory_20261214.md) · [HHI 评估](../../ATG_E4_HHI_20261214.md) · [终止区间](../../ATG_E42_Terminal_20261214.md)

[逐序列位置对照图](window-comparison.svg)

## 主面板

C/E 七条，每条 A、B 两处短窗，各 32 帧 × QP22/27/32/37，56 个配对点，14 条四点曲线。A、B 表示不同源起点。11 个点复用筛查流，其余 45 个点有原生价格记录。56 对都实际生成码流并解码验证，2 对同时从原图运行两次完整搜索。另见 [E4.2 同一批点的独立登记](terminal/README.md)。无补点。全帧表现未测。

|文件|口径|
|---|---|
|[CE_points.csv](CE_points.csv)|原始与候选总码率、分量 PSNR、源位置、帧数、程序模式和输入输出指纹|
|[CE_curves.csv](CE_curves.csv) · [CE_means.csv](CE_means.csv) · [CE_average.csv](CE_average.csv)|每条完整曲线、等权合并及位置均值，含 HHI 和完整文件两个口径|
|[CE_single_qp.csv](CE_single_qp.csv)|单点替换诊断，每次只动一个 QP，其余三个均用 Current|
|[CE_flow.csv](CE_flow.csv) · [CE_cost_summary.csv](CE_cost_summary.csv)|真实位数差、估价误差、CTU 区间及帧费用、分组统计。Jpoints 是价格样本分母|
|[CE_transfer.csv](CE_transfer.csv) · [CE_certificate.csv](CE_certificate.csv) · [CE_segments.csv](CE_segments.csv)|同一次 BD 积分的分点贡献、负权质量和复算差、按时间段求和的贡献，单位为百分点|
|[CE_substitution.csv](CE_substitution.csv) · [CE_context.csv](CE_context.csv)|末端递推的两方向整字节归因。saved 按节省为正，pp 按候选减参考为正。SPS 和防竞争单列|
|[estimates.csv](estimates.csv) · [scenarios.csv](scenarios.csv) · [tails.csv](tails.csv)|实测 short 与不同尾窗的假设情景、组内重采样和去一序列统计。假设情景不进入结果台账|
|[sensitivity.csv](sensitivity.csv)|限定单点漂移与 PCHIP 负权质量时的条件上下界及临界偏移，非新测曲线|
|[运行凭据](manifest.json)|提交、源码配置、视频片段和二进制指纹摘要，不含原始媒体与设备路径|

CE 的 56 点全部来自下方清单的子集，不能相加。unseen_title 为 BQMall、RaceHorsesC、FourPeople，未用于估计系数。其余四条在另一个不相交位置拟合过。screen 参与选择深度。A 窗不用于选择深度，E4.2 则参考了已有样本。旧版本数据保留在以下快照。

[首批 18 个主面板点的快照](pilot18/README.md)包含 11 个筛查复用点和 7 个新增点，单独保存。

[B 位置 28 点首轮完整快照](panel_B/README.md)覆盖七条序列，含 11 个复用点和 17 个新点。被中断的试验在成功恢复或重测后才登记。首次不齐全与本次完整的子集都按原样保留。

## 时间数据

[编码汇总](encode_timing.csv)、[编码四次一组](encode_blocks.csv)、[逐次编码](encode_individual.csv)和[解码汇总](decode_timing.csv)、[解码四次一组](decode_blocks.csv)、[逐次解码](decode_individual.csv)使用 CPU 秒。耗时变化用百分数。单独的[整数写入时间](emission_time.csv)使用毫秒和每个常规位的纳秒数，不和整机时间混合。

## 开发、检查和主面板的完整目录

共 177 条评估记录。128 条来自 32 份 C/E 档案的 4 种深度，另有 D 类两个旧点、两个原生双编码检查，及 45 个主面板新点。D 类既有单点与原生复核可能用到同一条内容，计为两种试验，不能当成两份独立样本。这里的 curves、average、single_qp 专指开发阶段的完整四点曲线。主面板单独使用上表 CE_ 前缀。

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
|[native_replay.csv](native_replay.csv)|直接调用 HHI 两套 BinEncoder 库，对 177 个配对输入的原始与候选载荷分别比较完整字节|
|[validation.csv](validation.csv)|已有 64、96 或 160 帧的前缀回测，含中间长度，百分数和百分点。按最长端点计算误差时同一条源记录只取一次|

## 状态和完整性

- fit 是拟合，screen 是开发筛查，aux 含重叠及不同长度辅助点。offcenter、LB32、RA33 为 D 类校验。case 中 s 是源位置，q 是 QP，f 或 p 为帧数或前缀。partial 为历史前缀，按可核对的逐帧位数、帧率和十六进制 PSNR 计算，不填缺失点。
- 两端的 status 使用项目积分函数约定。位数来自实际字节。仅 native_pair 为真时才有两次原生搜索。固定语法重放要求原子流逐字节一致、新流用真实解码器恢复、状态事件及三分量校验全部通过。
- 位数差、J 差、BD-rate 以候选减 Current 为正负约定。saved、gained 和归因按节省为正。rho 和 kappa 是有利量除以不利量，分母为零记 inf。pooledPct 为位数相加后的变化率。每条完整四点曲线由项目积分函数和工作簿等价公式分别计算。
- 宏关闭、深度 0 及冻结表版本的启动语义见系统报告。只恢复完成的检查点，跨恢复计时不参加开销结论。旧的长任务没有完整曲线，不作正式数值登记。
