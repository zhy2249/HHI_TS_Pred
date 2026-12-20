# TQ6　短窗四点与条件读出结果

[研究说明](../../atg_tq6/README.md) · [实验清单](catalog.csv) · [开发冻结记录](freeze.md) · [输入与配置指纹](inputs.csv)

LB_HIGH，NumSignPred 4，重训练 Current，输入 8 位、内部及输出 10 位，时间步长 1。主表为 RaceHorsesC 从 160、FourPeople 从 448 分别取 3 帧，QP22、27、32、37。按序列、分量先在共同质量范围内积分对数码率，再作 (6Y+U+V)/8，最后两片等权。无缺失和补点。计费包含参数集和起始码，排除前后缀 SEI。

| 方案 | 对照 | RaceHorsesC | FourPeople | Y | U | V | 6:1:1 |
|---|---|---:|---:|---:|---:|---:|---:|
| F5 | Current | -0.34171% | -0.20256% | -0.30125% | +0.12071% | -0.49032% | -0.27214% |
| F3 | Current | -0.33632% | -0.21176% | -0.32868% | +0.11286% | -0.33313% | -0.27404% |
| S1 | Current | -0.32865% | -0.22220% | -0.32383% | +0.09629% | -0.35668% | -0.27542% |
| S2 | Current | -0.27865% | -0.22423% | -0.30293% | +0.07145% | -0.26536% | -0.25144% |
| S1 | S2 | -0.04946% | +0.00221% | -0.02084% | +0.02517% | -0.08913% | -0.02363% |
| S1 | F5 | +0.01347% | -0.01959% | -0.02282% | -0.02459% | +0.13702% | -0.00306% |
| S2 | F5 | +0.06311% | -0.02171% | -0.00195% | -0.04929% | +0.22661% | +0.02070% |
| S1 | F3 | +0.00805% | -0.01040% | +0.00494% | -0.01648% | -0.02252% | -0.00117% |
| J3 | Current | -0.86169% | -1.12295% | -0.99398% | -0.98627% | -0.98841% | -0.99232% |
| J3-S1 | Current | -1.19736% | -1.35141% | -1.32405% | -0.89903% | -1.35176% | -1.27439% |
| J3-S1 | J3 | -0.33847% | -0.23109% | -0.33339% | +0.08814% | -0.36610% | -0.28478% |

## 数据来源

- [56 项信号](signals.csv) · [逐帧质量与 VCL](frames.csv) · [逐序列逐 QP](tq6_points.csv) · [曲线和积分区间](tq6_curves.csv) · [两片汇总](tq6_results.csv)。复用项目 ts_results_ledger 的自检、sequence_result 和 qp_result。
- [单 QP 替换](tq6_qps.csv) · [替换均值](qp_means.csv)。只将目标点换成试验值，保留参考的另外三点。不可直接相加。
- [主原生记录](native.csv) · [逐帧变化](frames6.csv)。S1、S2 各八点，编码器重建与独立解码逐样本比对。复用并回读前轮 Current、F3、F5 及 J3-Add，参见 [TQ5 独立版](../atg_tq5_solo/README.md) 和 [TQ5](../atg_tq5/README.md)。
- [J3 加 S1](joint.csv) 复用 S1 闭环决策，八点整数重写及解码。[组合复编](joint_repeat.json) 和[压紧版复编](published_repeat.json) 各复核 RaceHorsesC QP37。S3 用 S1 同路径，见[解码、身份和分析器核验](duplicate.csv)。
- [迁移单点](transfer.csv) · [两种方向差异](transfer_compare.csv) · [逐帧](transfer_frames.csv)。BQMall 137 和 Johnny 333，各 3 帧 QP32，S1、S2 实编，Current 复用。未测其他 QP，未计算 BD-rate。
- [交叉读出](paired_points.csv) · [历史与读出拆分](cross_parts.csv) · [逐帧路径](paired_frames.csv) · [固定路径条件曲线](paired_conditional.csv)。只改当帧的输出，不用替代输出更新参考。与主表隔离。
- [频域代理](freq_summary.csv) · [分支成本和阈值](choice.csv) · [方向筛选](pre.csv) · [固定路径局部量](shadow.csv) · [等效统计](shadow_summary.csv) · [样本核验](check_all.csv)。局部等效变化以正值表示节省，不是闭环 BD-rate。
- [合法查询穷举](exhaust.csv) · [最小性见证](clique.csv) · [TU 计数](workload.csv) · [逐点 CPU](times.csv) · [汇总 CPU](times_summary.csv)。每点一次预热、五轮交替同核，报告 CPU 时间中位数和上下限。
- [工程版本](version.json) · [改动清单](changes.csv) · [编译身份](programs.csv) · [宏零回退](fallback.json)。未运行大规模、全帧和服务器测试。
