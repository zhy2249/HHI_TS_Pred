# E9.3　参考条件重构与预测预算

[设计与结论](../../../atg_e9/06_relative.md) · [构建与交接](../../../atg_e9/05_build.md) · [程序身份](catalog.json) · [冻结规则](method.json)

2026-12-17。各组统一 LB_HIGH，步长 1，QP22、27、32、37。主表 CE3、B3 各两片三帧，CE32 七片各 32 帧。264 个方法点含同一窗口多方法，165 条直接曲线，660 条单点替换。相同片名不同位置及长度分开。MarketPlace 的 10 位三帧 QP37 独立列示。未含待齐的 RitualDance 四个点。未进行正式全帧实验。

- [逐序列逐 QP](s3_points.csv) 记录 HHI 位数、文件总位数、总码率、Y/U/V PSNR、Current 同点、E85-M 位数、片段位置、证据类型、码流哈希和来源。率从净位数、帧率和帧数换算。哈希 SEI 排除在 HHI 净位数外。reference 为原始 Current，offline 仅指本表未由这项核验收据覆盖，rewritten_decoded 为整数重写后原生解码，native_exact 为独立编码逐字节核对。
- [逐序列曲线](s3_curves.csv) · [分组均值](s3_means.csv) · [类别](s3_class.csv) · [单点替换](s3_qp.csv) · [替换均值](s3_qp_means.csv) · [按时间分解的位数](s3_pieces.csv) · [单点](market.csv)。逐分量按项目 PCHIP 对数码率积分，再 6:1:1 加权，最后片名等权。替换仅将所指 QP 换成候选，其余点保持相应参考，不能直接加总。分段区间从零计，两端包含，单独按前缀差计算。
- [开发对照](screen/means.csv) · [开发逐点](screen/points.csv) · [曲线](screen/curves.csv) · [替换](screen/qp.csv)。nod 取消深度，rel 加入尺度，plain 为无深度的重分配，synth 加入尺度并重分配，rich 打开更多帧间表，upper 保留高档预算，cut_D 是保留深度的重分配。开发用临时 SPS 标记，只计整数写出。主表仅对冻结模式用正式研究标记重新写出。history 与 dev32 是五片开发组的两个部分，分别有二片和三片。
- [表资源](table3.csv) · [控制检查](gates3.csv) · [从原视频编码](native.csv) · [重建逐点](reconstruction.csv) · [S2 解压构建](build_S2.csv)。重建表的 sec 为核验过程的输出，专门的性能数据另列。
- [三帧交替计时](pilot3/all.csv) · [逐点](pilot3/points.csv) · [汇总](pilot3/means.csv) · [32 帧交替计时](long3/all.csv) · [逐点](long3/points.csv) · [汇总](long3/means.csv)。两组都用同核五轮，每点五个执行位置各一次。
