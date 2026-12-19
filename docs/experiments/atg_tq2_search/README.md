# TQ2　量化搜索与可恢复的变换方向

2026-12-19。依据 [TQ2 原文](../../external_inputs/TQ2.md) 和 [优先级与评价调整](../../external_inputs/TQ2_focus.md)。本阶段不以独立的 H8 成绩代替变换量化验证，0.50% 为长期目标。

- [整数分配的精确判据](01_boundary.md) · [量化搜索算法](02_solver.md) · [真实路径与反例](03_validation.md)
- [反射对称下的不可恢复集合](04_lifting.md) · [嵌套恢复和收缩证明](05_geometry.md)
- [Z1 整数算法与真实算例](06_z1.md) · [局部失真](07_evidence.md) · [原生结果及工程说明](08_native.md)
- [数据索引](../results/atg_tq2_search/README.md) · [D1 上一卷](../atg_tq2_dq/README.md)

编码端的 D1 搜索研究与改变合成变换的 Z1 分开比较。前者以精确参照和局部候选为主，后者完成独立编解码。没有将收益叠加。就部署次序而言，保留 D1 作为实现成本较低的规范性候选，Z1 作为研究重建方向的反例及后续基准。两者都不能宣称已取得稳定 BD-rate 改善。

## 脚本交接

1. 轮次与源码　TQ2-Z1 独立本地原型。文档分支 codex/atg-tq2。
2. 方法与顺序　重训练 Current 和 Z1，后者 `JVET_BJUT_TQ2_Z1` 取 1，SPS 0xD2B1。
3. 对照与通道　LB_HIGH，DepQuant 1、NumSignPred 4、帧采样步长 1。
4. 测试矩阵　RaceHorsesC 起点 160，FourPeople 起点 448，各 3 帧 QP37，均已完成。
5. 程序与产物　普通编解码器、分析器，保留逐帧 PSNR、码量及重建摘要。
6. 写表与回传　两点仅作一致性和传播检查，不补为 BD-rate。
7. 本轮验收　无新增脚本或服务器排队任务，不进行正式全帧。
