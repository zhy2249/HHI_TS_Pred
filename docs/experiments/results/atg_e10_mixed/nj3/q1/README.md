# NJ3-Q1　宏 386 的 Q 族冻结拆分

[报告](../../../../atg_e10_mixed/nj3_q1_results.md) · [各族收益与时间](key.csv) · [全部开关](modes.csv)

## 结果范围

- [输入](cases.csv)为 64 个历史工作点，window 标出原始四套窗口，pools 指去重的 LB 四片 C、三片 E、七片与 RA 四片 C。汇总有交集，不作重复加权。
- [点表](points.csv)包含每模式 64 点。码量、kbps、PSNR 和 Current 参考同列，码量含实验信令，排除核验 SEI。输入指纹 source、输出 digest。[重放核验](proof.csv)中 reference 和 full 指完整文件复现，empty_payload 指追加模式标识之前的文件。
- [分量及直接对照](direct.csv)、[逐序列](curves.csv)、[语法族分解](decomp.csv)。试验对参照直接计算，负值为节省。solo 为单开，same_header 为单开对同信令 Empty，add_N 为保留 N 再加本族，last_Q 和 last_Full 分别为 Q 内及完整 386 末加，remove 为移除代价。
- [QP 逐片](qp.csv)及[QP 汇总](qp_mean.csv)的每项只替换一个 QP，其余三个点取该行参照。这些结果不能相加。四点齐全，无补点。
- [查表及存储](resources.csv)、[冻结物理表](spec.csv)、[恒等开关](aliases.csv)、[主窗访问](access.csv)、[按点访问](family_by_case.csv)、[调用总量](totals.csv)、[族内上下文线索](detail.csv)。后者以及 gain 字段是名义节省，正值有利。Q12 不消耗预测权值。
- [计时顺序](schedule.csv)、[逐次记录](cpu.csv)、[同核对照](timing.csv)、[工作点](elapsed.csv)、[按轮](rounds.csv)及[基线波动](jitter.csv)。时间比参照为 100%。delta_pp 按 Current 秒数归一。计时含预热，轮号 0 不纳入统计。
- [原生复编码](native.csv)和[解码复核](decode.csv)为流程一致性验证。[关闭与非法宏](macro.csv)、[源码变化](changes.csv)、[完整源码指纹](files.csv)、[构建程序](apps.csv)、[交付物](packages.csv)。原始视频、日志、源码、训练权值、码流和构建产物不随文档分支上传。
