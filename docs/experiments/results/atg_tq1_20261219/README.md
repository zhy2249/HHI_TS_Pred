# TQ1　历史观测与数学枚举

仅数据登记，2026-12-19。复用 E11 原始重训练 Current 的 LB_HIGH 存档，非分离模板排除，亮度普通残差。RaceHorsesC 从 224 与 160 起，FourPeople 从 512 与 448 起，QP22、37 各三帧。main、hold 是对应的原档案标签。两者均有既往使用。没有新的编解码、时间测量或 Y/U/V 与 6∶1∶1 BD-rate 结果。无需更改服务器 RD 数据源。详细定义见[研究报告](../../atg_tq1/README.md)。

| 文件 | 行单位、分母与指标 |
|---|---|
| [signals.csv](signals.csv) | 每帧。sig 为三分量显式 Sig 数，pool 为亮度结构筛选，zero 为本次零位分母。possible 为有后续能切换模式，switched 为原后续实际触发，either 为后续基础偏移改变。both 为交集，shifts 与 gshifts 为事件次数 |
| [swaps.csv](swaps.csv) | 每帧、幅值对、扫描间距与剩余位置档。n 为符合条件的对数。same 为对全部共同后续相等，fixed_same 仅比原后续。cancel 为单改各自可区分、联合不可区分的对数 |
| [bridges.csv](bridges.csv) | 每帧、幅值对及位置档。n 为相距两步的候选数，same 为组内相等，cert 为另有组外列相等证明，dc_cert 为其中首组。index_sq 是平方索引距离之和 |
| [classes.csv](classes.csv) | 每个三元组，size 为幅值表示数，c2、c3、c4 为每步最多改 2、3、4 处的连通分量数 |
| [width.csv](width.csv) | width 为同一三元组下可出现的低频幅值和占用二元组数 |
| [cells.csv](cells.csv) | 每帧。eligible 为完整五点域，flex 有其他表示，support 有同支撑替代，neighbors 为替代总数，low 为存在平方位移不超过 9 的替代，width 为二元组数之和。multi 为多个连通分量，cross9 等为对应平方位移限制下存在跨分量终点，bridge4nine 另限四处。contrast9、cheaper9 为有不同特征、有更低双参数价格 |
| [contrast.csv](contrast.csv) | 以五点样本为单位。主位置拟合。uniform_bits 与 contrast_bits 是同类条件下的理想总对数费用，最后一列为两者之差除以样本数。按范围各自汇总，禁止跨范围重复累加 |

原始输入指纹及按类汇总的充分统计量随本地复算附件交付。复核对 E11 的 records.bin 和 E10.4 逐帧 events 先核查存档摘要，再逐事件对齐上下文编号及原概率行。分析源码包 SHA-256 为 fe7004fc790b7fa89311ec6318c07d24103701cff2409583bea3b6dfe620cbd9。常规测试层次、旧有原生率失真成绩按 [E11 原始登记](../atg_e11_20261218/README.md)。
