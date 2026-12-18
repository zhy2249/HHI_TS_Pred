# E10.4　编码决策专项

[原始点](points.csv) · [逐片](curves.csv) · [合成](means.csv) · [帧哈希](frames.csv) · [来源](catalog.json)

主参考为原始重训练 Current。J1 保持决策并做整数重放和原生解码。J1R2、J1R3 分别为全步、半步原生闭环。RaceHorsesC 从 224 帧起，FourPeople 从 512 帧起。三帧四点，未补点。

[影子比较](shadow.csv) · [不改决策的两点](checks_1.csv) · [全步](checks_2.csv) · [半步](checks_3.csv)

[另用 L1 的前缀分析](decisions.csv) · [三候选界](result.json) · [整数与动态规划检查](numerical.json) · [Lean 编译记录](lean.txt)。前缀费用为区间条件下的误差统计，不是反馈后的实际码率。
