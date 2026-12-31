from study import *
def add(p,m,text):
 s=p.read_text()
 assert m in s and 'E10-M1-ST1'not in s,p
 p.write_text(s.replace(m,text+'\n\n'+m,1))
add(D/'README.md','- 2026-12-26 · [E10-M1-AB1','- 2026-12-26 · [E10-M1-ST1 单项独立收益与标准化拆分](atg_e10_mixed/standalone.md) · [12 项工具](atg_e10_mixed/standalone/tools.csv) · [E10-A0 历史直接比较](results/atg_e10_20261217/A0/A0_standalone_review.csv)')
add(S.parent/'README.md','后续设计见 [E10-M1-AB1','按用户澄清，当前主问题是 [E10-M1-ST1 每项独立应用于原始 Current 的收益](standalone.md)。AB1 仅保留为早期的联合模型诊断设计。')
add(D/'TS_Predictor_Experiment_Log.md','## 2026-12-26 · E10-M1-AB1','''## 2026-12-26 · E10-M1-ST1　单项独立收益与标准化工具

[研究设计与交接](atg_e10_mixed/standalone.md)。依据用户澄清，当前目标改为每项分别接到重训练 Current，独立构造、训练和计价。原 AB1 不再作为本轮执行矩阵。明确区分纯运动、配准像素及校准的上游依赖。按原始点复算历史 A0 九类独立模型，登记其中与 M1 相同的 BQMall、Johnny LB 两片窗口。新 ST1 尚未编译、训练、编码或计时。''')
add(D/'results/README.md','- [E10-M1 四点','- [E10-A0 历史独立模型及与 M1 同窗的 LB 两片复核](atg_e10_20261217/A0/A0_standalone_review.csv) · [原逐点](atg_e10_20261217/A0/A0_points.csv)')
add(A/'README.md','|查询表|数据行|','2026-12-26 · [九项单独对 Current 的原范围和同窗复核](A0_standalone_review.csv)。每项四行，含 Class C、Class E、七片等权和 BQMall、Johnny 两片等权。原逐点、逐 QP、分量曲线与解码记录不变。')
f=D/'TS_Predictor_Results_Ledger.md'
s=f.read_text().replace('最后更新于 2026-12-20。','最后更新于 2026-12-26。',1);f.write_text(s)
add(f,'## 2026-12-20 · E10-M1 和用户原版工作簿','''## 2026-12-26 · E10-A0　历史单项结果复核

[各单项 Y/U/V 与 6∶1∶1](results/atg_e10_20261217/A0/A0_standalone_review.csv) · [原始点与参考](results/atg_e10_20261217/A0/A0_points.csv) · [逐片](results/atg_e10_20261217/A0/A0_curves.csv) · [逐 QP](results/atg_e10_20261217/A0/A0_qp.csv)。原重训练 Current，LB_HIGH 32 帧，QP 22、27、32、37。九项共 252 个原候选点、63 条完整曲线。C 四片、E 三片、七片等权和 BQMall、Johnny 两片等权。固定路径整数重放并原生解码，无补点。沿用原 A0 登记，本次不新增 ST1 或 RA 实测结果。''')
