# SIR-D6-34　相对末位置与联合观测

[报告](../../../atg_e10_mixed/sir_d6_34.md) · [实验身份](catalog.csv) · [三版参数](cards.csv) · [逐通道算例](example.csv) · [D6-33](../sir_d6_33/README.md)

## 固定决策短窗

- [实际计费源点](ctc.csv) · [历史参照](historical.csv) · [四点逐片](bd.csv) · [配置内平均](bd_summary.csv) · [按单个 QP 替换](qp.csv) · [替换后平均](qp_summary.csv)。新版本为 Refit34、Radius34 和 Offset34，另三项为原版参考。A4、Joint27 复用旧版本已核验曲线。输入和结果以 cid、版本及指纹定位，PSNR 来自相同重建。短窗 BD-rate 负数表示改善。
- [相对 Current 和 567 的逐点实际费率](raw_rate.csv) · [相对 Slim30 和 Refit34 的逐点差](matched.csv) · [同 QP 均值](matched_qp.csv) · [逐片剔除](omit.csv)。每条曲线直接积分，单点费率差与单点替换结果分列。
- [八维状态和固定数据](memory.csv) · [二进制分段](sections.csv) · [逐轮](timing.csv) · [分点 CPU](time_points.csv) · [汇总](time_summary.csv) · [删轮](drop.csv) · [单位性能](unit.csv)。第 0 轮预热。六点六程序各六轮，逐点进程 CPU 中位数求比，各点等权。没有测完整视频编码时间。

## BVI-DVC

- [分区](split.csv) · [教师差距](gap.csv) · [节点观测](node_total.csv) · [历史分配](share_total.csv) · [短期记忆](hold_total.csv) · [80 项交叉检验](axis.csv) · [同旧地址的条件检验](contrast.csv)。后三项诊断对照不能直接换算为真实 BD-rate。
- [九种分配方案](orbit_cards.csv) · [开发载荷](orbit_total.csv) · [独立目录重复训练](repeat.csv) · [错误信令](negative.csv)。p0 是浮点续训后打包的定点模型，p1 再经过量化感知训练。最终三版均取 p0。开发和复核分开。
- [预检](native_select.csv) · [逐点](fee_select.csv) · [逐片](seq_select.csv) · [均值](net_select.csv) · [历史复核](native_check.csv) · [逐点](fee_check.csv) · [逐片](seq_check.csv) · [均值](net_check.csv)。BVI 以 Current 整流文件归一，正值表示节省。参考流重放并核对既有摘要，checked 为此次候选新解码帧次。
- [预检计时](pilot_time.csv) · [逐点](pilot_points.csv) · [开发平均](pilot_roll.csv) · [敏感性检查](timecheck.csv)。限固定四个开发点，未混入 CTC 计时。没有正式全帧或服务器任务。
