# SIR-D3　N07 与 N02 的低维联合统计

[数学推导、完整规则和结果](../../../atg_e10_mixed/sir_d3.md) · [SIR-D2](../sir_d2/README.md) · [旧参考](../nj3/q2/points.csv)

复用原事件。无新视频测试，无新 BD-rate 和编解码时间。所有收益值均为名义费用差除以整点 Current 比特，正值表示节省。差值按百分点报告。D3-F 为 F2_6-safe，D3-P 为 P1_6-auto，D3-B 为 F1_6-auto，D3-M 为 tI_F8-skip。tI_F8 为原 567 的等价数值表示。

- [主对照](scorecard.csv) 含 140 个读法的 pair 合计和主要候选的两方向拆分。pre 为初始冻结项，follow 是追加分析。old 为 567 的原贡献，saving 为新贡献，ret 为二者比率，change 是新减旧。total 是只换所列方向的整体名义估算。其余 234 个响应不改。
- [窗口分组](gains.csv) · [工作点范围](cases.csv) · [输入可用性](availability.csv) · [逐点](points.csv) · [按片段](by_title.csv) · [按 QP](by_qp.csv) · [去单片敏感性](sensitivity.csv)。both 按两窗四点共 16 个点在每个配置内平均。N07 只有 36 点可完整替换，四个额外点未混入四点汇总。LB7 和 RAC 仅使用 N02 完整输入。各表的主候选范围见报告。
- [分语法](breakdown.csv) · [独立贡献和交互差](factorial.csv) · [合并索引的解析增量](lift_stats.csv) · [切片分组的梯度与曲率](moments.csv) · [逐事件例子](example.csv)。moments 的 fit 为拟合，dev 用于开发，check 仅作后验证据，系数来自 BVI 记录。
- [代数维数](rank.csv) · [真实可达性](support.csv) · [上轮复核](d2_check.csv) · [X14、Y11 标量运算对照](previous.csv) · [紧凑参数](sizes.csv) · [命中时逻辑成本](cost.csv) · [折回完整模型的费用](whole.csv)。全模型另计统一概率映射。逻辑读包含活跃的校准系数对，静态字段生产与控制逻辑需要继续评估。
- 完整材料由本轮离线复核包交付。仓库文档只保留主要结果及小体积派生表，不上传模型、源码、视频或原始轨迹。
