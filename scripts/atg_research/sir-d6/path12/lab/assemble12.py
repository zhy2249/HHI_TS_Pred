from twelve import *
s=(lab11/'publish11.py').read_text()
def replace12(v):
 return v.replace('from eleven','from twelve').replace('527d50b5c93b8704d166d38cc991bd4fd6611864','6e4dacece06530f8ffdbdc2ab23dd45bb573b20f').replace('sir_d6_11','sir_d6_12').replace('SIR-D6-11','SIR-D6-12').replace('sir_d6_10','sir_d6_11').replace('SIR-D6-10','SIR-D6-11').replace('tab11','tab12').replace('tb11','tb12').replace('pub11','pub12').replace('work11','work12').replace('Pulse4','Axis4').replace('Pulse8','Axis8').replace('Scale8','Pulse8')
out=replace12(s[:s.index('for key in ')])
out+="""for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic fee_total fee_points fee_clips fee_qp capacity sections split load captures residual_budget verification lag_comp lag_clip link_score ml_test sign_test curves'.split():
 pending[z/(key+'.csv')]=(tb12/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-12　Axis4 与 Axis8

[理论、算法和实验](../../../atg_e10_mixed/sir_d6_12.md) · [身份清单](catalog.csv) · [输入窗口](panel.csv) · [符号来源](captures.csv) · [核验](match.csv) · [身份负例](negative.csv)

## 实际码量与复杂度

- [汇总](bd_summary.csv) · [四点直接积分](bd.csv) · [配置差异](split.csv) · [实际码率及 PSNR](ctc.csv) · [单点](raw_rate.csv) · [各基准差异](point_differences.csv)。固定决策算术写出和原生解码，负 BD-rate 有利。
- [逐 QP 汇总](qp_summary.csv) · [逐片逐 QP 替换](qp.csv) · [去片敏感性](stability.csv)。一次仅替换一个实测点。
- [解码时间](time_summary.csv) · [六个工作点](time_points.csv) · [五轮及预热](times.csv) · [计时波动](sensitivity.csv) · [存储](memory.csv) · [程序分区](sections.csv) · [567 归一效率](value567.csv)。Axis4 无同批 Pulse4 计时。
- [BVI 35 流](bvi_charges.csv) · [完整文件](bvi_bits.csv) · [已核验事件](verification.csv) · [访问](load.csv) · [逐点负担](traffic.csv) · [旁路转入](ep.csv)。
- [匹配基线](fee_total.csv) · [分片](fee_clips.csv) · [逐点](fee_points.csv) · [QP](fee_qp.csv) · [名义与整数差异](residual_budget.csv) · [历史能力](capacity.csv)。Axis8 对 Pulse8，Axis4 对 Pulse4，正为占 Current 的节省百分点。BVI 文件含 SEI，CTC 不含。

## 验证与消融

[原上下文多尺度检验](curves.csv) · [方向初筛](sign_test.csv) · [联合回归](ml_test.csv) · [符号和幅值通道](link_score.csv) · [方向与缓存](lag_comp.csv) · [逐开发片源](lag_clip.csv)。

拟合和开发均按原 BVI 片源分组。最终冻结的 Axis8 采用 k=1、b=9，Axis4 采用 k=0、b=8。b 是索引位数。k=3～5 只用幅值调制项，k=0～2 采用两项联合。二阶估计、名义费用和四点实测曲线分开记录。'''
assert not any(f.exists()for f in pending)
"""
out+=replace12(s[s.index("insert(docs/'README.md'"):s.index('## 2026-12-29 · SIR-D6-11 局部点积与历史误差')]).replace('用局部点积预测后续误差','直传符号与相对位置').replace('分项证据共享与校准替换','直传符号的独立增量与成本')
out+="""## 2026-12-29 · SIR-D6-12 直传符号的因果预测

[理论与实际短窗](atg_e10_mixed/sir_d6_12.md) · [结果索引](results/atg_e10_mixed/sir_d6_12/README.md)。在两个原等概率任务上按方向累计已解符号的乘积。Axis8 和 Axis4 分别对 Pulse8 和 Pulse4 直接积分，两种配置都改善。Axis8 的 LB 七片仍未达到 −3%。首帧贡献较高，未外推全帧收益。''')
"""
out+=replace12(s[s.index('def entry('):])
put(lab12/'publish12.py',out)

