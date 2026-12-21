# 4　Current 中真正受约束的部分

逆扫描顺序为 $L,L-1,\ldots,0$。$L$ 是最后非零位置，$m=|q|$，$p=m\bmod2$，$s=a+2b$。Current 的起始状态为 0，采用

$$
T_p(a,b)=(b\oplus p,a),\qquad
n=\begin{cases}0&m=0,\\2m-a&m>0.\end{cases}
$$

偶数边及零边去向为 0213，奇数边为 1302，按状态 0 到 3 读。两个零恢复本状态，完整 16 位零组的跳过因此合法。相位 $a$ 决定当前重建轨。显著性分组依次为 0、1、0、2，Rice 零位置为 $(1+a)2^k$。

## 4.1 近零分界容易读错

设 $u=|x|\cdot Q_{\mathrm{scale}}/2^{Q_{\mathrm{shift}}}$。启用 DQ 时加数为负的 1.5 个单位。$u<1.5$ 只生成 $n=1,2$。否则取

$$
f=\max(1,\lfloor u-1.5\rfloor),\qquad n=f,f+1,f+2,f+3 .
$$

另有零候选。邻近动态范围边界时原程序先夹紧起点。0.5 是未启用 DQ 的设置。四个连续正索引各占一个模 4 类，同一相位下，同类正索引有相同的幅值奇偶。

## 4.2 实际约束

源码位置包括 DepQuant.cpp 的 initQuantBlock、preQuantAbsTCQ、xDecide 和 dequantBlock，Rom.cpp 的状态表，Rom.h 的 g_goRicePosCoeff0，ContextModelling.cpp 的 m_sigFlagCtxSet 以及 CABACWriter 与 CABACReader。Current 还维护邻域、系数组、常规位余额、符号预测和变换合法性，这些都未缩成四个数学状态。
