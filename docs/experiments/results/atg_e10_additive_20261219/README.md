# J3-Add　数据核验

[完整报告、构建与限制](../../atg_e10/08_additive.md)

cur 为原始重训练 Current，old3 为 E10 Light U3p deep，g0 为回退，g1、g2 为未更换的 VRM-L、W1，g3 为交付版纯加性模型。主组 LB_HIGH 四点按各片独立 PCHIP 积分，原始计费位排除 MD5 校验 SEI。新组 3 为固定决策重放加独立原生解码验证，不能等同全量原生编码。cur 直接复用已验证的原始编码。组 1、2 和旧组 3 采用冻结历史码流并复核原生解码。编号为 qp 的表是单独替换一个点的曲线诊断，不能相加。

screen 包含开发、筛选和最终冻结方案，部分行共用模型。仅 frozen / dense 对应本次发布。开发用主组，不视为独立盲测。未经最终核验的行是整数重放证据。activity 给出冻结版的表数、位数与读取次数，条件数按地址需要的六位计，未扣除硬件或编译器可能复用的比较。resource 按本机构建的具名符号计，无法覆盖所有内联指令与控制。controls 说明控制编码参考程序和重建后程序的指纹差异。ra、lb 中的 encoder 是实际原生编码程序，decoder 是复查程序。分量质量与每点原始码率列在 points。

clock 按进程 CPU 秒计，正反序各一轮。pressure 的四点是 all 的子集，另有宏 0。不要重复计权。[文件、源码、配置和程序 SHA-256](catalog.json)。

| 文件 | 含义 | 记录数 |
|---|---|---|
| [points.csv](points.csv) | 逐序列、QP、码率与分量质量 | 140 |
| [curves.csv](curves.csv) | 直接四点积分 | 42 |
| [qp.csv](qp.csv) | 单点替换诊断 | 168 |
| [screen.csv](screen.csv) | 模型筛选记录 | 39 |
| [activity.csv](activity.csv) | 纯加性主表调用 | 20 |
| [resource.csv](resource.csv) | 可执行文件静态符号统计 | 2 |
| [controls.csv](controls.csv) | 宏 0、1、2 程序身份差异 | 6 |
| [lb.csv](lb.csv) | LB 原生 Class B 两帧 | 4 |
| [probe.csv](probe.csv) | 原生编码对整数重放 | 1 |
| [ra.csv](ra.csv) | RA 原生 41 帧及重建 | 4 |
| [ce_g1_g2.csv](ce_g1_g2.csv) | 组 1、2 的 56 点复查 | 56 |
| [ce_g3_old3.csv](ce_g3_old3.csv) | 新旧组 3 的 56 点复查 | 56 |
| [means.csv](means.csv) | 分类及七片均值 | 18 |
| [clock.csv](clock.csv) | 每次解码 CPU 秒数 | 176 |
| [time.csv](time.csv) | 分组计时 | 7 |
| [perpoint.csv](perpoint.csv) | 每工作点正反序复核 | 100 |
