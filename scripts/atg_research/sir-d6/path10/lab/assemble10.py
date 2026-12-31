from ten import *
z=(lab9/'publish9.py').read_text()
def global10(q):
 return q.replace('from nine import','from ten import').replace('c6ad0ff3c1eedbee2f299e288885a875a725c720','5f9407bfba3316a49cbfe243760f4586ebfd879b').replace('sir_d6_09','sir_d6_10').replace('SIR-D6-09','SIR-D6-10').replace('sir_d6_08','sir_d6_09').replace('SIR-D6-08','SIR-D6-09').replace('work9','work10').replace('tab9','tab10').replace('tb9','tb10').replace('pub9','pub10').replace('Flow8','Scale8').replace('Flow4','Scale4').replace('Proj4','Flow8')
a=global10(z[:z.index('for key in ')])
a+="""for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic task_gain fee_total fee_points8 fee_clips fee_qp capacity8 bounds sections split development development_points acquisition screen seek transfer_summary metric_loss gradients'.split():
 pending[z/(key+'.csv')]=(tb10/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-10　训练时的尺度与整数表示

[推导和结论](../../../atg_e10_mixed/sir_d6_10.md) · [程序与模型](catalog.csv) · [输入及窗口](panel.csv) · [解码哈希核验](match.csv) · [身份负例](negative.csv)

## 四点、复核与复杂度

- [分量与 6∶1∶1 汇总](bd_summary.csv) · [逐片直接积分](bd.csv) · [同名四片](split.csv) · [逐点计费与 PSNR](ctc.csv) · [单点码量](raw_rate.csv) · [逐点变化](point_differences.csv)。CBR 以外的固定决策短窗，负 BD-rate 有利。范围差仅比较两组结果，不充当直接 BD-rate。
- [QP 汇总](qp_summary.csv) · [逐片逐 QP](qp.csv) · [逐一去片](stability.csv)。单点替换其余三点取对应参考。
- [原生时间](time_summary.csv) · [六个工作点](time_points.csv) · [180 次计时](times.csv) · [顺序波动](sensitivity.csv) · [固定与动态资源](memory.csv) · [相对 567 效率](value567.csv) · [程序分区](sections.csv) · [位宽上界](bounds.csv)。
- [35 条 BVI 旧流](bvi_charges.csv) · [重放明细](bvi_bits.csv) · [名义、载荷、实际文件](fee_total.csv) · [逐点](fee_points8.csv) · [逐源](fee_clips.csv) · [逐 QP](fee_qp.csv) · [分支](task_gain.csv) · [D4 同窗口名义对照](capacity8.csv) · [计数器访问](traffic.csv) · [旁路转入](ep.csv)。费用节省以正数表示，分支不是独立消融。

## BVI 拟合与开发

[只读采集](acquisition.csv) · [语法条件](screen.csv) · [逐步条件校准](seek.csv) · [跨帧对照](transfer_summary.csv) · [方向导数](gradients.csv) · [变体与压紧](development.csv) · [开发逐点](development_points.csv) · [量化代价](metric_loss.csv)。

same4、same6 对应相同固定衰减训练四轮和六轮，fixed 为其延长，scaled 从同一第六轮延续，scratch 为同步衰减从零拟合。scratch 的 C16_0_13 为最终量化的来源。packed 中 V2 和 V8 分别为 Scale4 和 Scale8。bits、control、coeff、ep 均为相对 Flow8 的名义节省百分点。含未来或同帧真值的诊断不进入实际模型。
'''.replace('CBR 以外的固定决策短窗','固定决策短窗')
assert not any(f.exists()for f in pending)
"""
a+=global10(z[z.index("insert(docs/'README.md'"):z.index("## 2026-12-29 · SIR-D6-09 预测变化与后继状态")]).replace('复用预测变化驱动下一次状态更新','学习率、权值衰减和可观测误差').replace('复核与速度来源','四点、同核复核与消融').replace('预测状态与同实现对照','同训练起点与取整对照').replace('预测变化的两处用途','冻结模型和工程性价比')
a+="""## 2026-12-29 · SIR-D6-10 训练和有限精度的共同代价

[推导与结果](atg_e10_mixed/sir_d6_10.md) · [复核材料](results/atg_e10_mixed/sir_d6_10/README.md)。从同一起点确认稀疏行收缩对后期预测的影响，按未来可见度量化条件与读出向量。两版各在 44 个短窗上比 Flow8 节省实际计费比特，Scale8 的 LB 七片与 RA 四片均未达到 −3%。六点解码开销与上版接近，单位存储和单位时间收益仍低于 567。''')
"""
a+=global10(z[z.index('def entry('):])
put(lab10/'publish10.py',a)

