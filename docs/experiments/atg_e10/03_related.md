# E10　与前序研究和已有技术的关系

## 1　前序研究的留用和改变

- [原始 ATG 手稿](https://github.com/openai/math/blob/0a7d702ba75db81ba09de7600adeefcd637588c1/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L234-L270) 在共享索引、几何定标和相容运算下讨论张量结构。E5 的内部文献卷已对照其基本假设。E10 把“哪些消费者能分开一份过去”具体化为剩余地址序列与区间动作的共同区分。不同地址的出现不独立，访问分布不均匀，状态合成不交换，算术区间存在历史反馈。因此没有直接使用原始张量谱定理推算码率，也没有把整数算术编码等同于 ATG 的算术条件。
- E5 以逐级遗忘和共同可区分性为出发点。E6-A1 限定丢弃的只能是辅助预测信息。E7-A1 说明共享状态与选择应联合评价。本轮把基础对象换成单个常规事件内部的状态变换。所有可行后缀的相邻切口恰好给出最小表示，若只保留当前已知的实际后缀还能提前判断可忽略的前缀。代价包括实现真正请求的多数方向和整数宽度。
- E4.1 的历史查表、E8 的跨上下文信息分析以及 E8.1 至 E8.5 的路径、几何和并列阈值构造提供了观测接口。E9 增加参考亮度、结构图、运动配准、系数路径和多时间尺度观测。A0 按来源重新拟合，不能当作旧代码每一个宏的精确拆解。U2 和 U3 没有调用 E85-M、E9 或 A0 的概率预测输出。用于学习阈值的全观测模型不随程序部署。
- E8.5 已有六个判据拼出地址的结构，E9 已研究按目标概率重新量化及更新。因此必须把可平移、可裁剪、顺序依赖的有限状态学习与早期地址生成本身区分。U1 是一般受限转移的探索。U2、U3 确立三整数的可组合结构、按后续映射重拟合和全局访问分配。若去掉学习边界并且中间不饱和，模型退化为已有的加性离散基函数形式。

## 2　公开工作的边界

[Fraunhofer HHI 的 CABAC 说明](https://www.hhi.fraunhofer.de/en/departments/vca/research-groups/video-coding-technologies/research-topics-of-video-coding-technologies-group/past-research-topics/statistical-modeling-coding/context-based-adaptive-binary-arithmetic-coding-cabac.html)区分二值化、上下文、常规与旁路编码。[VVC 量化与熵编码论文](https://refubium.fu-berlin.de/bitstream/handle/fub188/33130/Quantization_and_Entropy_Coding_in_the_Versatile_Video_Coding_VVC_Standard.pdf#page=10)讨论每个上下文维护两个概率估计。[四假设估计器研究](https://research.mpu.edu.mo/en/publications/using-four-hypothesis-probability-estimators-for-cabac-in-versati-2/)也在探索不同的概率估计和更新开销。E10 保留实验软件中原有的更新律，将先前合法语法和重建信息作用于单次事件内的状态。参考软件的具体实现以冻结源码为准，不把实验语法当成 VVC 标准。

[基于神经网络实现 CABAC 的公开专利说明](https://patents.google.com/patent/US11323716B2/1)已考虑由学习模型改进语法或概率预测。[CatBoost 论文](https://papers.neurips.cc/paper/7898-catboost-unbiased-boosting-with-categorical-features.pdf#page=6)讨论对称决策树。因而由样本学习条件、用多个二值比较形成地址，以及用数据构造预测器都不能单列为 E10 的首创。这里每个地址对应一个可作用于不同输入的状态变换，而非独立的语法概率。

[Papadantonakis 等的饱和累加论文](https://cas.ee.ic.ac.uk/people/nachiket/publications/sataccum_jrnl.pdf)已说明可将饱和累加改写为结合运算并采用并行前缀计算。E10 的定理 1 作为必要的已有运算基础。递推分段、拉格朗日下界、多选择背包、条件熵与 KL 分解也都有一般理论基础。数学卷的贡献候选是将后续条件的实际整数动作区分和任意后缀代价下的可训练区间联立，给出紧的显式矩阵复杂度阶以及从中可以直接计算的资源选择。工程贡献候选是用一套这样的预测状态实现多源联合建模和实码流验证。没有完成覆盖全部专利权利要求、标准提案和相关论文的排查，不能据此认定全球首创或自由实施。

## 3　证据如何改变结论

A0 各来源独立有用，联合节省显著低于简单相加。U1 在完整模型上未稳定证明较自由的转移优于平移。U2 和 U3 的边界在冻结模型中影响大量事件，重新拟合后平均增益很小。仅依靠新边界无法解释整体 2% 左右的结果。共同的预测任务、同时读取多源证据、按同一个目标选择地址和分配访问，已能让受限模型拿到大部分节省。把额外区间边界作为可替代的灵活性而非必需的复杂度，是对原始假说的修正。

跨领域创新的强度仍需用独立复现、跨配置实验、同复杂度替代结构和更全面的文献核对判断。此轮没有证明击败全部既有方法，也没有发起正式全帧测试。
