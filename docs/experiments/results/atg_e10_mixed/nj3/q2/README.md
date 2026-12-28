# NJ3-Q2　预测模式和 LFNST 多任务共享

[技术报告及交接](../../../../atg_e10_mixed/nj3_q2_results.md) · [主表](key.csv) · [身份登记](catalog.csv) · [Q1 原分解](../q1/README.md)

## 查询

- [宏和 SPS](modes.csv)中 0 为原始重训练 Current。386、508、517、567 分别为原模型 R、预选有符号 S、紧凑 K、非负倍率 V 的完整实现。每族内部训练四个任务。其余语法均保留宏 386 的实现。[逻辑开关](links.csv)有 224 个名称，映射到 221 个实际身份。范围列 0 为仅选中族，1 为回填，2 为仅 Q。arms 前后四个数分别是 Q06 与 Q14 的任务取表方式，0 关闭，1 原模型，其余对应[模型库](banks.csv)。
- [输入](cases.csv)为 64 个历史工作点，按 case 可关联[逐点](points.csv)、[轨迹核验](validation.csv)及[重放复现](proof.csv)。重建一致，PSNR 取已验证 Current。每点保留码量、标识、参考、kbps 和 SHA-256。
- [配置及分量](direct.csv)、[逐序列](curves.csv)、[各版对照](summary.csv)中 trial 相对 ref。负值节码，wins 为总比特严格更少的点数。main、hold、extra 和 later 四个窗口不重叠。LB7、LBC、LBE、RAC 从上述位置取样，不能重复合计。[不含主窗两片](outside.csv)另取各配置五个不同内容，重复位置先作片内平均，wins 是节码的片数。
- [独立和替换顺序](increment.csv)依次为 standalone 对 Current、delta 对原单族、after_other 在单开另一族后加本族、last 完整版本末加、alone_full 仅将本族换新、after_swap 另一族已换新再替换本族。[联合](joint.csv)直接对 Current、原两族、507 或 386。[子任务](parts.csv)按 R、S、K 列单开、末加和关闭。f=2、3 代表 Q06、Q14。[单 QP 逐片](qp.csv)及[按配置](qp_mean.csv)只替换单点，其他三个 QP 用参照，不能相加。
- [BVI 来源](inputs.csv)、[地址构造](growth.csv)、[设计](design.csv)、[开发](development.csv)、[评分](dev_summary.csv)、[按任务](dev_tasks.csv)、[冻结方案](choices.csv)、[定稿](final.csv)、[重复训练](repeat.csv)。开发费用为名义码长，测试结果采用短窗整数重放。BVI 参与训练，CTC 不参与训练。
- [逐事件汇总](activity.csv)、[按子任务读表](cost_tasks.csv)和[查表成本](cost.csv)。[同核用时](timing.csv)、[逐点](elapsed.csv)、[逐轮](iterations.csv)、[波动](noise.csv)、[运行顺序](schedule.csv)和[CPU 秒数](cpu.csv)。主计时 6 轮，补充 2 轮，轮 0 预热。Previous 为 Q1 的 386 原程序，R-F 为新程序走原 386。
- [小样](native.csv)、[解码核验](decode.csv)、[关闭及非法宏](macro.csv)、[源码变化](changes.csv)、[文件清单](files.csv)、[构建](apps.csv)、[交付指纹](packages.csv)。视频、码流、源码、模型权值、原始轨迹和二进制程序不随文档分支上传。
