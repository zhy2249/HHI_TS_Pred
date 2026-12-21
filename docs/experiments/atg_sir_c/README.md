# SIR-C　跨事件整数状态与码长保护

[正式六节目标](../../external_inputs/SIR-C.md) · [SIR-A](../atg_sir_shared/README.md) · [SIR-B](../atg_sir_b/README.md)

**按确认研究边界的条件交付。** 优先保留 C3-R 作为独立的规范性理论候选。A 用旁路短幅值集合和排名代替原首位。B 的简单放大与立即归还方案暴露出舍入和负移位问题。C 将候选权重和实际区间倍率统一为整数份额，C3-R 再用参考保护和条件重启限制原始载荷损失。

在同一语义路径、同一独立起讫及本文定义的新终止规则下，每条子流对齐前原始载荷相对 Current 最多增加一位。这个结论允许没有正收益。它不约束最终封装最多增加一位。未证明独立候选稳定获得额外 0.30% 或 0.50% 节码、解码时间降低 5% 或编码时间降低 10%。

第 20 节的条件代入只评价 C4 保留历史 E11-F5 优势的能力。约 0.31% 是在明列格式、子流和费用假设下的历史总位数比较下界，不能算作独立新增收益、实际新编码结果或 BD-rate。旧 F5 不是 TQ5 的同名版本。

## 阅读顺序

- [可逆终止证明](12_tail.md)与[手算例子](16_example.md)给出改动如何落在具体码字上。
- [参考保护](22_guard.md)、[重启](23_credit.md)及[完整执行示意](33_appendix_state.md)定义 C3-R。
- [比较](29_compare.md)、[不可辨识性](30_ceiling.md)、[阶段判断](32_end.md)给出不能继续声称收益的原因。

## 本轮依据

只做源码静态核对、旧结论复核、数学推导、手算与公开研究比较。无新增编解码、轨迹、训练、数值扫描、算法仿真、计时或实测台账。使用 [TQ6 回退身份](../atg_tq6/usage.md)，重训练初始化开启，E10、TQ5、TQ6 均为零。独立原始基准源码树为 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。

| 研究问题 | 源码与历史结论 |
|---|---|
| VCL 入口、终止和输出 | EncoderLib/BinEncoder.cpp 的 start、encodeBinEP、encodeBinTrm、writeOut、finish，DecoderLib/BinDecoder.cpp 的对应处理 |
| 宽度上下界 | CommonLib/Contexts.h 的 getLPS 与 CommonLib/Contexts.cpp 的 m_RenormTable_32 |
| 余数和零位置 | CommonLib/Rom.h 的 g_goRicePosCoeff0，EncoderLib/CABACWriter.cpp、DecoderLib/CABACReader.cpp 的 residual_coding_subblock |
| 对齐、填充和转义 | EncoderLib/EncSlice.cpp、EncGOP.cpp、NALwrite.cpp 和 CommonLib/BitStream.cpp |
| 旧覆盖范围 | [SIR-A 输入和原始比特](../atg_sir_shared/04_data.md)与[首门限范围](../atg_sir_shared/09_matched.md) |
| F5 旧窗口 | [E11 整数价格](../atg_e11/02_engine.md)、[原结果](../atg_e11/04_results.md)、[同机时间](../atg_e11/08_timing.md)、[版本表](../atg_e11/09_delivery.md) |

## 目录

- [1 先把可回收的损失分清楚](01_problem.md)
- [2 SIR-A 与 SIR-B 的限制分别在哪里](02_loss.md)
- [3 Current 中无法靠缓存消除的费用](03_host.md)
- [4 候选 A 把旁路首位变成共享集合](04_A.md)
- [5 候选 A 的可逆规则和反例](05_Acode.md)
- [6 候选 A 的结构性失效与修正](06_Afailure.md)
- [7 候选 B 的第一版及推翻理由](07_Bfail.md)
- [8 重构 C 用整数份额同时表示概率和容量](08_Cstate.md)
- [9 从证明确定整数分配规则](09_apportion.md)
- [10 不溢出、不倒读、未修正时无反复取整](10_invariant.md)
- [11 逐条路径的损失界](11_bound.md)
- [12 把终止区间同时用作余额结算](12_tail.md)
- [13 可独立定义的三份额规则](13_model.md)
- [14 发送端和接收端的共同动作](14_procedure.md)
- [15 唯一恢复与实现边界](15_decodability.md)
- [16 手算一次真正跨事件的改善](16_example.md)
- [17 防竞争、子流边界和填充](17_wrapper.md)
- [18 把历史结果转为条件保护界](18_bridge.md)
- [19 把载荷界换成整流界](19_quantity.md)
- [20 历史量级、差距和反证](20_evidence.md)
- [21 反证 为什么不直接选择 C4](21_fail.md)
- [22 推荐构造 C3-R 受保护的整数状态](22_guard.md)
- [23 保护过强时如何恢复学习](23_credit.md)
- [24 不依赖旧预测表的收益条件](24_protected.md)
- [25 从目标反推哪些统计必须成立](25_coverage.md)
- [26 有限状态本身要付什么价](26_limits.md)
- [27 第二次结构反证 冷路径仍然可能变慢](27_dual.md)
- [28 时间目标需要什么覆盖率](28_speed.md)
- [29 同一边界下的竞争判断](29_compare.md)
- [30 无法由历史汇总消除的不确定性](30_ceiling.md)
- [31 规范性与已知研究的界线](31_normative.md)
- [32 阶段判定与最小证据](32_end.md)
- [附录 A 推荐规则的完整执行示意](33_appendix_state.md)
- [附录 B 内容反向时还能保住什么](34_appendix_switch.md)
- [附录 C 编码端的安全淘汰界](35_appendix_search.md)
- [附录 D 只计算实际被选择的后继](36_appendix_moments.md)
- [附录 E 一个能辨别量级的解析条件](37_appendix_threshold.md)

## 给脚本窗口的交接说明

1. 轮次与来源　SIR-C，文档分支 codex/atg-tq6。独立说明见本页和正式目标。
2. 方法与顺序　A、C3、C4、C3-R 为理论定义。优先 C3-R，原终止和新终止不可混用。
3. 对照与通道　重训练 Current 作为原规则，保留同等优化的旧实现、直接高精度混合和整段选优三个对照。当前不运行。
4. 测试矩阵　空。本轮的已有 C/E 数字均来自已报告结论，未授权复跑。
5. 程序与产物　没有生产源码、部署二进制或新增模型。交付推导、伪代码、手算和条件界。
6. 写表与回传　不生成正式 RD 曲线、服务器汇总或新实测台账。原始位、条件推论和历史 BD-rate 始终分开。
7. 当前验收　理论阶段按研究边界交付。没有待执行的脚本任务。第 32 节的最小证据需用户另外决定。
