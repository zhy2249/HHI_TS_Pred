# TQ7　实测结果和诊断清单

[技术报告](../../atg_tq7/README.md) · [实验清单](catalog.csv) · [样本](train_obs.csv) · [保留窗口](hold_obs.csv) · [版本及二进制摘要](binary.csv) · [身份核验](identity.csv)

## 1　原生四点

重训练 Current，LB_HIGH，逐帧，NumSignPred 4。RaceHorsesC 从 160 开始，FourPeople 从 448 开始，每个 QP 取 3 帧，QP22、27、32、37，8 位输入、10 位重建。四点均实测无补点。每片先计算分量 BD-rate 再加权，最后等权统计。下表负值为节码。

| 方案 | 条件 | Race % | Four % | Y % | U % | V % | 6:1:1 % |
|---|---|---:|---:|---:|---:|---:|---:|
| C2 | 原分辨率 | −0.08204 | +0.01785 | +0.02620 | +0.02491 | −0.43889 | −0.03210 |
| C2 | 中心 128×128 | −0.28528 | +0.42213 | +0.34384 | −0.75693 | −0.75870 | +0.06842 |
| N1 | 中心 128×128 | −0.48228 | +0.90329 | +0.09709 | +2.88411 | −1.78265 | +0.21050 |

- 原分辨率为 832×480 和 1280×720。[原始点](fullres_signals.csv)、[对照](fullres_points.csv)、[分量曲线](fullres_curves.csv)、[四点汇总](fullres_results.csv)、[逐 QP 替换](fullres_qps.csv)、[逐帧](fullres_frames.csv)、[码流分项](fullres_nal.csv)、[变化量](fullres_changes.csv)。
- 中心裁剪的左上位置分别为 (352,176) 与 (576,296)。[原始点](pilot_signals.csv)、[对照](pilot_points.csv)、[分量曲线](pilot_curves.csv)、[四点汇总](pilot_results.csv)、[逐 QP 替换](pilot_qps.csv)、[逐帧](pilot_frames.csv)、[码流分项](pilot_nal.csv)、[变化量](pilot_changes.csv)。
- 每个逐 QP 替换值均将另外三点固定为 Current 后重新积分。没有相加。计费含起始码及参数集，不含前后缀 SEI。原分辨率 Current 复用已有点，候选解码逐帧核验。N1 未形成原分辨率四点结果。另有 [BQMall 功能点](smoke.csv)。

## 2　固定路径与原生搜索诊断

- N1 在 RaceHorsesC 160 三帧 QP37 的原生影子计价见 [总计](shadow_bills.csv) 和 [逐块等效 bit](shadow_units.csv)，未扣标识。两段训练片的早期原型另见 [BQMall](pilot_BQMall_s137_f3_q32.csv) 与 [Johnny](pilot_Johnny_s333_f3_q32.csv)。
- [N1 长窗口逐点](net_long.csv) 和 [汇总](summary_long.csv)。eq 为未扣版本的代理等效节省，net 为每份 SPS 扣 24 bit 的估计，postFixed 是按窗口总亮度误差计的节省，正值为改善。[整数重放](exact.csv) 与 [较长窗口](transfer.csv) 中 bad 为实现差异样本数。
- [C2 失真代理](proxyC2.csv) 未含符号价格或版本标识。[覆盖](coverage.csv) 按 Current 已选块的非零位置计算。所有 32 帧 LB 及 33 帧 RA 点均为冻结决策，不生成候选 BD-rate。

## 3　时间和配置

[四批解码合计](decode_all.csv) · [逐点](decode_pairs.csv) · [中位数](decode_medians.csv) · [首批](decode_rounds.csv) · [续测](decode_more.csv) · [编码计时](encode_rounds.csv) · [编码中位数](encode_summary.csv)。解码为原分辨率八点，编码为裁剪四点。CPU 以秒计，比例以百分数计，包含进程启动。其它原生记录所附 cpu_s 仅为运行记录。

[划分约定](policy.md) · [N1 锁定](freeze.txt) · [N1 文件](bundle.json) · [N1 差异](changes.csv) · [C2 锁定](freezeC2.txt) · [C2 文件](bundleC2.json) · [C2 差异](changesC2.csv)。筛选记录均为诊断用表，未计入主测曲线。没有正式全帧、服务器或 Class B 本轮实测。
