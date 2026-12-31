from ref import *
d=W/'docs/experiments'
def insert(f,key,s):
 p=d/f;t=p.read_text()
 if s not in t:
    assert t.count(key)==1
    p.write_text(t.replace(key,s+'\n\n'+key))
insert('README.md','- 2026-12-20 · [TQ4','- 2026-12-20 · [DQ 路径保留与实际失真诊断](atg_dq_retention/README.md) · [分层结果](results/atg_dq_retention/README.md)')
insert('results/README.md','- [TQ4','- [DQ 路径保留诊断，六段影子复核](atg_dq_retention/README.md)')
insert('TS_Predictor_Experiment_Log.md','## 2026-12-20 · TQ4','''## 2026-12-20 · DQ 原始合并损失与有限保留

[分析报告](atg_dq_retention/README.md) · [复算资料索引](results/atg_dq_retention/README.md)。主组四点等权，重排终态约 0.108%，末列之外的单次中途替换另约 0.111%。按当前非零数分流复查的局部空间约 0.205%。用旧滤波前代理筛选可能回退。三元组共同出口成立，但在两个追加片名上没有查到稳定可用的独立规范性增量。仅作分析，未进入闭环变更。''')
insert('TS_Predictor_Results_Ledger.md','## 2026-12-20 · TQ4','''## 2026-12-20 · DQ 路径保留诊断

[六段输入与指纹](results/atg_dq_retention/inputs.csv) · [局部度量](results/atg_dq_retention/README.md)。重训练 Current，LB_HIGH，三帧，RaceHorsesC 160 和 FourPeople 448 各 QP27、37，BQMall 137 和 Johnny 333 各 QP32。参考码流及编码重建 6/6 与存档一致。共 22776 个已选非零亮度 TU。未新增 RD 测点，不登记 Y/U/V 及 6:1:1 BD-rate。''')
