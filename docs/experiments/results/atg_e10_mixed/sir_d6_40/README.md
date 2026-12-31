# SIR-D6-40　从候选后继状态推导概率与写回

[方法与结论](../../../atg_e10_mixed/sir_d6_40.md)

[旧流与拟合范围](../sir_d6_37/panel.csv) · [定点布局和指纹](models.csv) · [梯度中心差分](gradient.csv)。

- [历次浮点与量化训练逐点](epochs.csv)及[按片源等权统计](learn.csv)。switch 和 qat 从 P16 开始，control 与 equal 从 R2p0 开始。equal 为统一训练条件下的量化权值，control 为其连续训练前段。
- [首批直接量化载荷](integer_switch.csv)及[相互比较](direct_switch.csv)。[终点写回定点结果](integer_qat.csv)及[相互比较](direct_qat.csv)。
- [每步写回同预算对照](integer_equal.csv)及[相互比较](direct_equal.csv)。正数为节省百分点。parent 是冻结 Cover37，0 是同条件重训对照，不能互相替代。开发点均完成父版逐行与压紧版读出核对。

仅用于 BVI-DVC 开发诊断，未使用 CTC，无新增短窗 BD-rate 或正式解码计时。
