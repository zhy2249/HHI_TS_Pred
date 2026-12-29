# SIR-D6-08　Proj1 与 Proj4

[推导、手算例与研究边界](../../../atg_e10_mixed/sir_d6_08.md) · [程序与方法](catalog.csv) · [输入点及起点](panel.csv) · [逐点核验摘要](match.csv) · [标识错配](negative.csv)

## 四点及资源

- [原始码量与参考 PSNR](ctc.csv) · [逐片曲线](bd.csv) · [平均](bd_summary.csv) · [逐片单 QP 替换](qp.csv) · [替换平均](qp_summary.csv) · [同比例点](raw_rate.csv) · [对照点差](point_differences.csv) · [每次删一片](stability.csv)。LB7 含 LBC、LBE，RAC 仅同名四片 C。计费去除 SEI，保留身份信令。负 BD-rate 表示节省。单点替换不能相加。
- [解码时间](time_summary.csv) · [逐点](time_points.csv) · [逐轮](times.csv) · [波动](sensitivity.csv) · [存储](memory.csv) · [567 归一效率](value567.csv) · [访问与限幅](traffic.csv) · [旁路](ep.csv)。cycle 0 排除。用每个配置三个固定计时点作解码成本估计。单位时间和单位存储收益各以 567 为 100%。3% 等比例值是参考，不代表实测。内存表以 B 计，567 使用同格式估算。其它对象列只给出相对原宿主的新增部分。
- [费用来源](fee_total.csv) · [逐点费用](fee_points8.csv) · [片源](fee_clips.csv) · [QP](fee_qp.csv) · [分支](task_gain.csv) · [A4 与 D4 历史同窗名义对照](capacity8.csv)。whole 为相对 Current 的同点节省，其他增量相对 Edge4。以对应 Current 文件比特为分母，首帧和后续为名义值。CTC 的去 SEI 码量与 BVI 的含 SEI 文件分开计。分支只反映费用发生位置。

## 非 CTC 拟合和验证

- [BVI 整数重放](bvi_charges.csv) · [逐流](bvi_bits.csv) · [冻结后消融](ablate_summary.csv) · [消融逐点](ablate_points.csv)。19 片源拟合、4 片源开发、6 片源历史复核。复核共 35 流。BVI 不报告 BD-rate，正值有利。over_cell 和 over_haar 是相同资源下对普通地址重选及仅开放单项差异重选的名义增量，未再次使用复核源调参。
- [原上下文各点](ctx_points.csv) · [更新方式](ctx_roll.csv) · [交互](ctx_interaction.csv) · [逐片重叠](ctx_overlap.csv)。只用八条既有 BVI 开发短流，保持原始算术读取，分支各自推进。未向未来帧写回反事实初始化。
- [价格](fee_summary.csv) · [符号高阶关系](wave_eval.csv) · [表地址](ad_summary.csv) · [状态数量](relay_summary.csv) · [路径计价](price_sweep.csv) · [反馈方式](pressure.csv) · [旧地址竞争](union_roll.csv)。预筛为开发诊断，均不等同于短窗结果。
- [二部图支撑](supports.csv) · [差异读出](contrast_roll.csv) · [资源分配](spaces.csv) · [开发同资源比较](fit_summary.csv)。span 44、48、52 依次开放普通地址、单条件差异和双条件纯交互。使用同一预算分别训练。Proj1 为编号 7，Proj4 为编号 17。
