# SIR-D6-23　同一组观测的读出和更新

[数学推导和实现](../../../atg_e10_mixed/sir_d6_23.md) · [实验身份](catalog.csv) · [固定参数](cards.csv) · [前一轮](../sir_d6_22/README.md)

## 冻结后四点与原生验证

- [窗口](panel.csv) · [实际计费与重建](ctc.csv) · [单点](raw_rate.csv) · [逐片](bd.csv) · [汇总](bd_summary.csv) · [单 QP 替换](qp.csv) · [单 QP 汇总](qp_summary.csv) · [删片敏感性](stability.csv)。无补点。负 BD-rate 表示节码。单点替换不相加。
- [逐帧一致性指纹](checks.csv) · [写出器与回读器](packets.csv) · [错标输入](negative.csv)。总共 616 点，其中新增 176 点，原解码验证与本轮新增分开标记。Split21 和 Fuse22 共用同一码流，使用 Fuse22 做同批对照计时。
- [CPU 时间](time_summary.csv) · [六点分解](time_points.csv) · [336 次轮换](times.csv) · [逐轮剔除](drop.csv) · [相对 567 的单位收益](unit.csv) · [资源](memory.csv) · [代码与只读段](binaries.csv)。计时第 0 轮预热，其余 7 轮使用相同设备及配对输入。
- [码量分段](frame_summary.csv) · [逐点分段](frame_points.csv)。相对 Split21 正值表示新增节省，分母为 Current 计费比特。另列 total 相对 Current 的总节省。未经视频重编码。

## 独立 BVI 证据与公式

- [预检](pre.csv) · [历史复核](bvi_summary.csv) · [逐流](bvi_points.csv)。真实文件节省按片源等权。未作 BVI BD-rate 推断。
- [机制消融](effects.csv) · [基础表和末级交叉](cross_summary.csv) · [交叉逐流](cross_points.csv)。正值表示比 Split21 多省的百分点。基础表编号 0、10、18 对应 325、266、168 张多条件表。结构标签首段为候选号，r 是发布间隔，m 是编号均值开关，p 是 12 位地址开关。same 为在相同规模基础表上对旧末级的差额。obj 是含验证包装的测试对象大小。
- [快慢选择](axes_variable.csv) · [八位置](axes_eight.csv) · [主版初始化](search_variable.csv) · [轻量初始化](search_eight.csv)。原子编号除以 32 的商为速度，余数为坐标，任务映射见 [界限](bounds.csv)。初值评分只用于研究教师轨迹的条件近似。
- [独立标量核对](scalar.csv) · [状态汇总](state.csv) · [算例](example.csv) · [数值梯度](gradcheck.csv)。动态字节数区分逻辑长期向量和带对齐及常量的运行对象。稳定界只对报告所述的平滑近似成立。

未使用 CTC 拟合或筛选。没有正式全帧、服务器任务、原生重新编码或硬件综合。