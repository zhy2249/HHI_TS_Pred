from eleven import *
s=(lab10/'publish10.py').read_text()
def v(q):
 return q.replace('from ten','from eleven').replace('5f9407bfba3316a49cbfe243760f4586ebfd879b','527d50b5c93b8704d166d38cc991bd4fd6611864').replace('sir_d6_10','sir_d6_11').replace('SIR-D6-10','SIR-D6-11').replace('sir_d6_09','sir_d6_10').replace('SIR-D6-09','SIR-D6-10').replace('tab10','tab11').replace('tb10','tb11').replace('pub10','pub11').replace('work10','work11').replace('Scale4','Pulse4').replace('Scale8','Pulse8').replace('Flow8','Scale8')
out=v(s[:s.index('for key in ')])
out+="""for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic task_gain fee_total fee_points8 fee_clips fee_qp capacity8 sections split sync attribution attribution_units probe_select_score teacher teacher_points rank_test lag predict_score ablation digital joint_compare trial_score fused_score quick_score quick precision route diagnosis diagnosis_score diagnosis_points load'.split():
 pending[z/(key+'.csv')]=(tb11/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-11　Pulse4 与 Pulse8

[原理、推导和完整实施边界](../../../atg_e10_mixed/sir_d6_11.md) · [程序和模型指纹](catalog.csv) · [测试点](panel.csv) · [核验](match.csv) · [身份负例](negative.csv)

## 实际计费

- [分量与 6∶1∶1](bd_summary.csv) · [逐片四点](bd.csv) · [同名四片](split.csv) · [实际计费和 PSNR](ctc.csv) · [单点](raw_rate.csv) · [对各基准的逐点差异](point_differences.csv)。固定决策算术重放及原生解码，负 BD-rate 有利。已计入 SPS 身份。
- [逐 QP 汇总](qp_summary.csv) · [逐片逐 QP](qp.csv) · [逐一去片](stability.csv)。一次替换一项，其余三点保留参考的实测值。
- [CPU 时间](time_summary.csv) · [六个工作点](time_points.csv) · [五轮与预热](times.csv) · [敏感性](sensitivity.csv) · [存储](memory.csv) · [按 567 归一](value567.csv) · [程序布局](sections.csv)。
- [BVI 复核 35 流](bvi_charges.csv) · [逐点](bvi_bits.csv) · [名义与实际](fee_total.csv) · [分点](fee_points8.csv) · [分片](fee_clips.csv) · [分 QP](fee_qp.csv) · [分支](task_gain.csv) · [同窗高容量对照](capacity8.csv) · [激活次数](load.csv) · [逐流逻辑访问](traffic.csv) · [旁路](ep.csv)。相对 Scale8 的名义节省以正数表示，按费用发生位置拆分，不能视为独立消融。

## 开发集与反例

- [内部反事实分解](attribution.csv) · [分支](attribution_units.csv) · [真实校准反馈](probe_select_score.csv) · [带固定后续修正的重训](teacher.csv) · [逐流](teacher_points.csv)。后续修正重训对照未用于冻结。
- [分段预测](rank_test.csv) · [时间常数](lag.csv) · [逐事件各方向](predict_score.csv) · [替换边界](ablation.csv)。off 为 0 时保留原结构，1 时移除旧仿射校准，3 时再移除路径计数。net 扣除被替换结构的损失。
- [整数精度](digital.csv) · [反馈位置](joint_compare.csv) · [通道数](trial_score.csv) · [选择方向](route.csv) · [读写共用](fused_score.csv) · [尾数和选择位图](precision.csv) · [完整整数开发](quick_score.csv) · [逐点](quick.csv)。S00_8 使用八位基础，B10_8 使用四位基础，两个冻结版本都取 shift 2，即每四次发布。
- [标量逐事件核对](sync.csv) · [第八坐标口径](diagnosis.csv) · [重选后开发集](diagnosis_score.csv) · [逐点](diagnosis_points.csv)。补充诊断未替换冻结表或重做 CTC 选型。'''
assert not any(f.exists()for f in pending)
"""
out+=v(s[s.index("insert(docs/'README.md'"):s.index('## 2026-12-29 · SIR-D6-10 训练和有限精度的共同代价')]).replace('学习率、权值衰减和可观测误差','用局部点积预测后续误差').replace('同训练起点与取整对照','分项证据共享与校准替换')
out+="""## 2026-12-29 · SIR-D6-11 局部点积与历史误差

[推导及复核](atg_e10_mixed/sir_d6_11.md) · [实验索引](results/atg_e10_mixed/sir_d6_11/README.md)。从局部点积和短状态中按任务选择 16 个共享方向。Pulse8 与 Pulse4 各在 11 条短窗曲线上优于 Scale8，Pulse4 时间略低，按 567 归一的效率仍不足。保留第八坐标在拟合与部署之间不一致的诊断。全阶段目标未完成。''')
"""
out+=v(s[s.index("def entry("):])
put(lab11/'publish11.py',out)

