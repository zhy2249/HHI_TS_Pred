# SIR-D6-67　宽模型的调用预算和历史代价

[方法与结论](../../../atg_e10_mixed/sir_d6_67.md)

BVI-DVC 52 条拟合流、20 条开发流。节省为正，单位为按相应 Current 文件位数归一的百分点。先片内再片间等权。调用比是常规判断的占比。

- [原生观察输入](input.csv) · [逐流复算](proof.csv) · [拟合语法](syntax_train.csv) · [开发语法](syntax_select.csv) · [分任务](roles.csv)。语法表中 extra 为两模型完整历史、固定混合相对 Core57 的名义增量。
- [选择与调用预算](coverage.csv) · [掩码清单](routes.csv) · [逐常规位重放](live.csv) · [平均](main.csv) · [逐点](points.csv)。coverage 中 earn、ideal、paid 分别是分数选择、同族事后上限、离散掩码的名义量。main 中 paid 才表示整数载荷。预算与开发调用率可能不同。
- [状态干预原记录](shadow.csv) · [逐点](alternate.csv) · [逐片](clips.csv) · [配置平均](history.csv) · [配对](paired.csv) · [直接差](contrast.csv)。0 沿用宽模型完整历史、1 跳过、2 清零、3 简化写入。后面三者均不更新宽端旁路。
