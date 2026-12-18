# E10.3 拟合分割与候选重放

[样本清单](cases.csv)记录原始 Current 片段、码率、定位及摘要。[基准身份](identity.json)与[目录校验](catalog.json)可单独核实。Catalog 的 m7、m8 重复对照失效，修正见 Repeat。早期 305 号字段依赖未完全移除，严格重训见 Strict。各组条件差值不可相加。

各目录的 points 表为每点的实际重写码流和基准数值，curves 为各标题分量及加权曲线，means 为可用类别均值，qp 为只替换一个 QP 的积分，segments 为首帧与后续差额。主组 CE32 和旧 alt32、CE3、alt3 分开。

- Width　[means](Width/means.csv) · [curves](Width/curves.csv) · [points](Width/points.csv) · [qp](Width/qp.csv) · [segments](Width/segments.csv)
- Catalog　[means](Catalog/means.csv) · [curves](Catalog/curves.csv) · [points](Catalog/points.csv) · [qp](Catalog/qp.csv) · [segments](Catalog/segments.csv)
- Repeat　[means](Repeat/means.csv) · [curves](Repeat/curves.csv) · [points](Repeat/points.csv) · [qp](Repeat/qp.csv) · [segments](Repeat/segments.csv)
- Direction　[means](Direction/means.csv) · [curves](Direction/curves.csv) · [points](Direction/points.csv) · [qp](Direction/qp.csv) · [segments](Direction/segments.csv)
- Renew　[means](Renew/means.csv) · [curves](Renew/curves.csv) · [points](Renew/points.csv) · [qp](Renew/qp.csv) · [segments](Renew/segments.csv)
- Joint　[means](Joint/means.csv) · [curves](Joint/curves.csv) · [points](Joint/points.csv) · [qp](Joint/qp.csv) · [segments](Joint/segments.csv)
- Flow　[means](Flow/means.csv) · [curves](Flow/curves.csv) · [points](Flow/points.csv) · [qp](Flow/qp.csv) · [segments](Flow/segments.csv)
- Precision　[means](Precision/means.csv) · [curves](Precision/curves.csv) · [points](Precision/points.csv) · [qp](Precision/qp.csv) · [segments](Precision/segments.csv)
- Visible　[means](Visible/means.csv) · [curves](Visible/curves.csv) · [points](Visible/points.csv) · [qp](Visible/qp.csv) · [segments](Visible/segments.csv)
- Strict　[means](Strict/means.csv) · [curves](Strict/curves.csv) · [points](Strict/points.csv) · [qp](Strict/qp.csv) · [segments](Strict/segments.csv)
- Turn　[means](Turn/means.csv) · [curves](Turn/curves.csv) · [points](Turn/points.csv) · [qp](Turn/qp.csv) · [segments](Turn/segments.csv)
- Chord　[means](Chord/means.csv) · [curves](Chord/curves.csv) · [points](Chord/points.csv) · [qp](Chord/qp.csv) · [segments](Chord/segments.csv)
- Selective　[means](Selective/means.csv) · [curves](Selective/curves.csv) · [points](Selective/points.csv) · [qp](Selective/qp.csv) · [segments](Selective/segments.csv)
- Near　[means](Near/means.csv) · [curves](Near/curves.csv) · [points](Near/points.csv) · [qp](Near/qp.csv) · [segments](Near/segments.csv)
