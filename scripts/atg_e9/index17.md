# E9.17　暂停前的测试记录

[收尾报告和归档交接单](../../../atg_e9/27_close.md) · [程序和配置身份](catalog.json) · [冻结状态](freeze17.json)

用户要求完成本轮后暂停。只归档已排定的短窗及 QP32、37 复编码，不含正式全帧。沿用[上一轮窗口](../part10/README.md)。主参考重训练 Current，增量参考 E85-M，直接对照 S16-35。S17-36、37、38 在表中分别记作 s17_cut、s17_budget、s17_coeff。LB_HIGH，NumSignPred=4，步长 1，QP22/27/32/37。冻结后使用 hold、extra、unseen32、freshB、market，前代已见过片名。

- [逐点](s17_points.csv) · [曲线](s17_curves.csv) · [汇总](s17_means.csv) · [分组](s17_class.csv) · [单点替代](s17_qp.csv) · [MarketPlace](s17_market.csv) · [四片三帧](common3.csv)。11 种方法，15 个四点位置，660 个方法点、825 条直接曲线、3,300 次单点替代。MarketPlace 单点另记，不进入积分。分量独立积分，再按 6:1:1 加权，同组片名等权。单点替代不可相加。四片三帧是开发样本，不等于全帧结论。
- [逐窗原生解码](checks.csv) · [原生编码](native.csv) · [模式选择与保护](gates.csv)。native_current 为原参考编码，native_exact 为独立编码与重写相同，integer 为重写，replayed_decoded 为重写后已原生解码。bits 排除检查用哈希 SEI，file_bits 是全文件位数。gates 含应当拒绝的控制，不能当作独立视频点。原生编码耗时只作记录。
- [首帧和后续帧](s17_pieces.csv) · [按窗口调用](visits.csv) · [按组调用](totals.csv)。anchor 是 S16-35，basic 是 S16-32，untouched 仅保留放宽的参考观测，不含分批校正。动态调用和旧幅值调用分列。high 表示高档参考节点访问机会。skips 是不再额外修正的常规位，这些位仍要正常解码。
- [三帧](pilot17/means.csv) · [32 帧首批](long17/means.csv) · [B 八帧](ritual17/means.csv) · [32 帧复测](repeat17/means.csv) · [逐轮](rounds.csv) · [跨批对照](summary.csv)。每批 all.csv 保存六种方法、六轮、四个工作点的 144 条计时、顺序和摘要。points.csv 保存中位数与极值。summary 的 pct 是同批逐点中位数求和后相比，full 为全部 CPU 秒之比，peak 是最高点，over 是六轮中四点总秒比大于 108% 的轮数。四个点的片名、QP、位置见报告。
- [开发消融](screen/screen_means.csv) 与同目录的 points、curves、qp 仅用于离线筛选，临时标记按真实长度计。不得直接用作原生运行编号。
