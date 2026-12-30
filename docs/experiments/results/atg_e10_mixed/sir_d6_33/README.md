# SIR-D6-33　D6-30 三版保真简化

[算法与实现](../../../atg_e10_mixed/sir_d6_33.md) · [原始版本](../sir_d6_30/README.md) · [本轮身份](catalog.csv)

- [源点](source.csv) · [逐片](bd.csv) · [四点汇总](bd_summary.csv) · [单 QP 替换](qp.csv) · [按 QP 汇总](qp_summary.csv)。从原 30 版的 44 个固定决策窗口提取，按实验身份和源流指纹核对。源点中程序和日志指纹属于原版，Small 的原生读入结果单列。按 curve 关联，不增加独立样本数。
- [原生核验](native.csv) · [拒绝错误标识](negative.csv) · [开发轨迹](proof_select.csv) · [历史复核](proof_check.csv) · [示例](example.csv) · [八维分量](lanes.csv)。新程序读旧流，MD5 与 Current 逐帧对齐。开发轨迹与历史复核相互隔离，原模型参数不变。
- [程序计时](timing.csv) · [逐点](time_points.csv) · [汇总](time_summary.csv) · [逐次删除一轮](drop.csv) · [单位收益](unit.csv)。CPU 以进程用户与内核时间之和计。逐点取中位数后求比，轮号 0 为预热。程序在不同执行顺位上各有一轮。每版只对同名原版求直接时间差。六点未包括 E 和 QP37。
- [开发对照](pilot.csv) · [诊断读表量](audit.csv) · [地址](address.csv) · [压紧布局](compression.csv) · [状态及读取](layout.csv) · [程序段](sections.csv)。诊断读取是观测表所需的逻辑字节，实际 CPU 另表记录。
- [历史曲线](history.csv) · [帧内和帧间](frames.csv) · [同任务依赖](dependency_summary.csv)。这三张表为同一比特流的既有统计。未做新训练、原视频重编码、编码计时、全帧或服务器任务。
