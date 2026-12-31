from ref import *
d=W/'docs/experiments'
def insert(file,marker,line):
 p=d/file;t=p.read_text()
 if line not in t:
    assert t.count(marker)==1,marker
    p.write_text(t.replace(marker,line+'\n\n'+marker))
insert('README.md','- 2026-12-19 · [TQ2-Z1','- 2026-12-19 · [TQ3-R2　率失真几何与可恢复的量化表示](atg_tq3/README.md) · [局部计价、原生短窗和验证](results/atg_tq3/README.md)')
insert('results/README.md','- [TQ2-Z1','- [TQ3-R2　局部价格、三帧原生和固定路径复核](atg_tq3/README.md)')
insert('TS_Predictor_Experiment_Log.md','## 2026-12-19 · TQ2-Z1','''## 2026-12-19 · TQ3-R2　受限联合重建

[理论、算法与源码说明](atg_tq3/README.md) · [结果与计量](results/atg_tq3/README.md)。从量化支撑和预测共同构造重建点。四个开发窗口全部覆盖 4244 个参考块，其中 967 个使用 R2 路径。按真实乘子及搜索失真换算，局部改善小于滤波前估计。初版 D3A1 在 ALF 特征生成阶段错误依赖预测缓冲，已排除。D3A2 将处理限定在预测有效的重建入口，四个原生点均通过解码一致性验证。闭环有双向波动，尚未建立稳定等质量节省证据。''')
insert('TS_Predictor_Results_Ledger.md','## 2026-12-19 · TQ2-Z1','''## 2026-12-19 · TQ3-R2　重训练 Current、LB_HIGH

[记录](results/atg_tq3/README.md) · [Current 与候选逐点](results/atg_tq3/rd_points.csv) · [逐帧](results/atg_tq3/frames.csv)。各三帧 QP27、37。RaceHorsesC 起点 160，码率变化依次为 +0.05151%、−0.37879%。FourPeople 起点 448，依次为 +0.37611%、−0.22928%。独立解码与编码重建 12/12 帧一致。22、32 未测，无 Y/U/V 及 6:1:1 BD-rate。PartyScene、KristenAndSara 各两段 32 帧仅记录旧流固定重建诊断。D3A1 全部排除。''')
