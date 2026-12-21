# 15　可用移位维护的轻量替代

## 15.1　避免累乘两个似然

只保留一个有界有符号状态 $a_t\in[-A,A]$，$0<A\le1/2$。以 $Q_{0,t}(1+a_tZ_t)$ 作为分布。事件结束后，令

$$
a_{t+1}=\operatorname{clip}_{[-A,A]}(a_t+\kappa\widetilde Z_t).
$$

各交错序列从零开始。在这一个公式中下标表示同一子序列的相邻更新。若 $A$ 为定点可表的边界，$\kappa$ 为二次幂，且增量用同一整数网格表示，状态更新只需移位、加法和饱和。计算概率和区间仍另有费用。

## 15.2　确定性代价界

对任意固定 $a\in[-A,A]$，区间投影不增加到 $a$ 的距离。将平方距离展开，

$$
(a-a_t)\widetilde Z_t\le
\frac{(a_t-a)^2-(a_{t+1}-a)^2}{2\kappa}
+\frac{\kappa}{2}\widetilde Z_t^2 .
$$

分别对 $d$ 条序列求和，取 $a=A\,\operatorname{sgn}(\sum Z_t)$。记 $V=\sum Z_t^2$、$\widetilde V=\sum\widetilde Z_t^2$、$E=\sum|Z_t-\widetilde Z_t|$。真实与量化增量的比较误差至多 $2AE$。再用对数下界得到理想节省

$$
G_{\mathrm{add}}\ln2\ge A|\sum Z_t|-\frac{dA^2}{2\kappa}
-\frac{\kappa\widetilde V}{2}-2AE-A^2V.
$$

若只知 $|\widetilde Z_t|\le1$ 和窗口长度上限 $N$，取 $\kappa=A\sqrt{d/N}$ 可最小化上式两项步长罚值的保守上界。用相邻的二次幂须重新代入，不假设无损。

## 15.3　与似然混合的取舍

加法状态没有前述逐序列至多一位的保护。误差反向或频繁变化时，可能比原模型更差。定点状态的量化误差应计入 $E$，使用近似概率或近似区间的影响再按第 11 节扣减。建议只在能够控制这些项时继续研究这一形式。
