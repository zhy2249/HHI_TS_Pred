# E10.2 拟合分割与候选重放

[样本清单](cases.csv)记录原始 Current 片段、码率、定位及摘要。[基准身份](identity.json)与[目录校验](catalog.json)可单独核实。T0 只运行开发和主窗口。Carrier 是受特征别名影响的诊断对照，修订版为 Basis。条件差值不可相加。

各目录的 points 表为每点的实际重写码流和基准数值，curves 为各标题分量及加权曲线，means 为可用类别均值，qp 为只替换一个 QP 的积分，segments 为首帧与后续差额。主组 CE32 和旧 alt32、CE3、alt3 分开。

- T0　[means](T0/means.csv) · [curves](T0/curves.csv) · [points](T0/points.csv) · [qp](T0/qp.csv) · [segments](T0/segments.csv)
- Trial　[means](Trial/means.csv) · [curves](Trial/curves.csv) · [points](Trial/points.csv) · [qp](Trial/qp.csv) · [segments](Trial/segments.csv)
- Phase　[means](Phase/means.csv) · [curves](Phase/curves.csv) · [points](Phase/points.csv) · [qp](Phase/qp.csv) · [segments](Phase/segments.csv)
- Arc　[means](Arc/means.csv) · [curves](Arc/curves.csv) · [points](Arc/points.csv) · [qp](Arc/qp.csv) · [segments](Arc/segments.csv)
- Plan　[means](Plan/means.csv) · [curves](Plan/curves.csv) · [points](Plan/points.csv) · [qp](Plan/qp.csv) · [segments](Plan/segments.csv)
- Carrier　[means](Carrier/means.csv) · [curves](Carrier/curves.csv) · [points](Carrier/points.csv) · [qp](Carrier/qp.csv) · [segments](Carrier/segments.csv)
- Basis　[means](Basis/means.csv) · [curves](Basis/curves.csv) · [points](Basis/points.csv) · [qp](Basis/qp.csv) · [segments](Basis/segments.csv)
- Gate　[means](Gate/means.csv) · [curves](Gate/curves.csv) · [points](Gate/points.csv) · [qp](Gate/qp.csv) · [segments](Gate/segments.csv)
- Epoch　[means](Epoch/means.csv) · [curves](Epoch/curves.csv) · [points](Epoch/points.csv) · [qp](Epoch/qp.csv) · [segments](Epoch/segments.csv)
- Useful　[means](Useful/means.csv) · [curves](Useful/curves.csv) · [points](Useful/points.csv) · [qp](Useful/qp.csv) · [segments](Useful/segments.csv)
- Burst　[means](Burst/means.csv) · [curves](Burst/curves.csv) · [points](Burst/points.csv) · [qp](Burst/qp.csv) · [segments](Burst/segments.csv)
- Robust　[means](Robust/means.csv) · [curves](Robust/curves.csv) · [points](Robust/points.csv) · [qp](Robust/qp.csv) · [segments](Robust/segments.csv)
- Scale　[means](Scale/means.csv) · [curves](Scale/curves.csv) · [points](Scale/points.csv) · [qp](Scale/qp.csv) · [segments](Scale/segments.csv)
