# E9.1 和 E9.2　短窗与原生核验

[空间模型](../../../atg_e9/02_geometry.md) · [时间模型](../../../atg_e9/03_temporal.md) · [信息依赖](../../../atg_e9/04_dependence.md) · [身份](catalog.json) · [模型档位](table2.csv)

主入口为 [全部逐点值](first_points.csv)、[各片曲线](first_curves.csv)、[分组均值](first_means.csv)、[类别](first_class.csv)、[单点替换](first_qp.csv)、[按 QP 分组](first_qp_means.csv)与[时间切分](first_pieces.csv)。scope 为 CE3、B3 或 CE32。CE3 与 B3 各两个片名三个连续画面。CE32 为七个 C/E 片名，每条 32 帧，不是全帧。cohort 为 main、classB、history、dev32、unseen32。后两批的源记录为 [三片开发位置](dev32.csv)与[两个保留位置](unseen32.csv)。相应 Current 参考都为原始重训练路径，S2 三档均使用独立整数写出并原生解码。逐点 status 里的 native_exact 仅表示该点还有新的原生回执。原始码率以 HHI 位数计算，文件总位数另列。分量按 Y/U/V 公共质量区间直接积分，6:1:1 先分量后加权，片名等权。

[原型曲线](prototype_curves.csv)及同名前缀的表将 geoA、R0 与 S1 中档分列。CE32-dev 仅五个片名。与主入口共享的参考行不得再次计数。单点替换列只替换指定 QP，另外三个点使用对应参考，结果不可相加。

[新原生编码](native.csv) · [解码与样本比较](reconstruction.csv) · [MarketPlace](market.csv) · [配置补测](alternates.csv) · [控制检查](gates2.csv)。MarketPlace 以及 RA 和 D 组仅有 QP37，不计算四点 BD-rate。MarketPlace 表中的 integer-replay 表示数值来源，四份字节核验见 native.csv。重启检查点、并行或诊断运行的编码耗时不得用于速度结论。

计时目录保存 meta、all、points 和 means。按 [R0](r0a/means.csv)、[S1](s1a/means.csv)、[S2 三帧](s2a/means.csv)、[S2 长窗](long2a/means.csv) 独立分母查询。每次用当批的原始参考程序，相同条件，不借用其它批次的 CPU 秒。

[分层新增贡献](layers/increments.csv) · [逐片名贡献](layers/sequence_increments.csv) · [逐点](layers/points.csv) · [累积曲线](layers/curves.csv) · [QP](layers/qp.csv)。各层按同预算重新拟合时间条件模型，次序为无新增参考、亮度范围、首图梯度、第二参考图、深度、运动。omit_full 即 S2 中档。其余仅作离线诊断，没有分配可部署标记。

[成本干预](cuts/means.csv)只在开发窗口计价。A 从中档移除幅值追加表，B 再移除帧间切片的 M 显著性修正，C 扩展至所有切片。D 基于 B 把部分计算转给帧间划分和模式，E 在此基础上采用更少的帧内表并取消所有 M 显著性修正。A 至 E 未作为可部署模式。逐点、曲线和 QP 分别在同目录 points、curves 和 qp 内。
