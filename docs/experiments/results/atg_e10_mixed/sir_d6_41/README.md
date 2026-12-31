# SIR-D6-41　节点信息、空间传递与路径更新

[方法与结论](../../../atg_e10_mixed/sir_d6_41.md)

[旧流和观察程序身份](streams.csv) · [配对来源](../sir_d6_37/panel.csv)。BVI-DVC 10 片源 52 条流拟合，4 个独立开发片源 20 条流选型。所有开发节省先逐流用重训练 Current 比特归一，再片内、片间等权。正数为节省百分点。

- [历史条件边际](role.csv) · [条件投影](predict.csv) · [逐点排序](ranking.csv) · [固定读出的实际干预](actual.csv) · [逐点](details.csv)。保持历史，不能直接用作各模块可实现的独立收益。
- [梯度](gradient.csv) · [节点学习](training.csv) · [逐点](progress.csv) · [整数载荷](bits_route.csv) · [直接对比](cash_route.csv) · [逐点对比](payment_route.csv)。route0 为重训，parent 为实际冻结的 Cover37。
- [空间对照](edge.csv) · [收益](edge_results.csv) · [逐点](edge_points.csv) · [融合参数](scales.csv) · [联合载荷](merged.csv) · [条件增量](unified.csv) · [直接对照点](unified_points.csv)。edge 的 id 0、1、2 是 Cover37、route6、route2，channel 0、1、2 是同时使用出现与误差、只用出现、只用误差。反馈和旁路采用 0 关 1 开，weight 按四分之一单位计。

仅为离线重放，未作新 BD-rate 或速度结论。
