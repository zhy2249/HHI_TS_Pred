# TQ18　原生短窗查询

[研究说明](../../atg_tq18/README.md) · [实验身份](../../atg_tq18/03_protocol.md) · [矩阵登记](catalog.csv)

本次先登记 AI。LB 与 RA 已启动，尚无四点结论。解码计时待主编码结束后单列。以下为 24 个主测点、96 个解码帧。未补点，未用历史曲线替代。负 BD-rate 表示节码，编码时间 100% 为同列对照。两片分别来自 C 和 E，本表不能代表完整类别。

## 两片等权

| 配置 | 方法 | 对照 | Y% | U% | V% | 6∶1∶1% |
|---|---|---|---|---|---|---|
| AI | B0 | Current | -0.1050 | -0.2698 | -0.4126 | -0.1640 |
| AI | D0 | Current | -0.1168 | -0.1006 | -0.1137 | -0.1144 |
| AI | D0 | B0 | -0.0117 | +0.1743 | +0.2994 | +0.0504 |

## 分序列

| 配置 | 片名 | 版本 | 对照 | Y% | U% | V% | 6∶1∶1% | 编码时间% |
|---|---|---|---|---|---|---|---|---|
| AI | RaceHorsesC | B0 | Current | -0.1575 | -0.7763 | -0.7229 | -0.3055 | 144.30 |
| AI | FourPeople | B0 | Current | -0.0525 | +0.2366 | -0.1022 | -0.0226 | 127.69 |
| AI | RaceHorsesC | D0 | Current | -0.2474 | -0.1633 | +0.5217 | -0.1407 | 148.79 |
| AI | FourPeople | D0 | Current | +0.0137 | -0.0380 | -0.7491 | -0.0881 | 119.53 |
| AI | RaceHorsesC | D0 | B0 | -0.0902 | +0.6166 | +1.2545 | +0.1663 | 103.41 |
| AI | FourPeople | D0 | B0 | +0.0667 | -0.2679 | -0.6557 | -0.0655 | 93.35 |

## 逐点与复算

- [原生点](points.csv) 给出帧数、计费位数、完整文件字节数、kbps、Y/U/V PSNR、进程 CPU 秒、应用秒、墙钟秒、最大 RSS（KiB）、指纹、片段、配置及程序身份。`decCpu` 是带输出及重建检查的运行，仅供追踪。`Idelta` 是编码顺序第一图位数。`headerCount` 只数新扩展。`trial` 与 `mode` 共同定位运行目录。
- [逐帧](frames.csv) 的 `qp0` 是命令 QP，`qp` 是实际帧 QP。`order` 为编码顺序，`poc` 为显示序。数据来自 `enc.log` 的 POC 行与十六进制分量值，核对 `dec.log` 同 POC 的 MD5。试验材料中的视频和原始码流仅保存在本地。
- [配对点](pairs.csv) · [实际码量与质量差](change.csv) · [四点曲线](curves.csv) · [等权](mean.csv) · [单点替换](qp.csv)。计算调用 `ts_results_ledger.py`。`qp.csv` 仅将对应 QP 换为方法实测值，余三点留在参考曲线。
- [帧型](frame_type.csv) · [逐图及分段](subsets.csv) · [分段逐 QP](subset_points.csv) · [以参考值替换一个 QP](leave.csv) · [费用敏感性](sensitivity.csv)。`restore_2` 按现有字加回每次两位，`without_sps_extension` 按每次名义 24 位估计移除版本费，`replace_chroma` 仅把两个色度分量 PSNR 固定在参考点。三者均不重新优化或编码，不计为新增测量。
- 尚未完成统一解码计时。 [单帧轮换](rotation.csv) · [单帧中位数](rotation_summary.csv)。
- [LB 与 RA 计划](long_plan.csv) · [程序](binaries.csv) · [源码](source_change.csv) · [码流拒绝](incompatible.csv) · [小块检查](smoke.csv) · [状态与存储](codecheck.csv)。
