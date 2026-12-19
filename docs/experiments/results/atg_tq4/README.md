# TQ4 数据索引

[研究报告与复现说明](../../atg_tq4/README.md)。重训练 Current，LB_HIGH，10 位内部精度，NumSignPred 4，DQ 1，采样间隔 1。原生每点三帧，数值栏未附单位的价格均以 bit 计。表中单点码率为正表示增加，等效节省为正表示改善。

| 文件 | 登记口径 |
|---|---|
| [测点表](RD.md) · [完整曲线输入](points.csv) · [未测点](curves.csv) | 复用 ts_results_ledger.py 进行缺点判定和表格生成。未测不插值，不加入正式测试库 |
| [原生结果](native.csv) · [逐帧](frames.csv) · [输入指纹](identity.csv) | 每条含配置、起点、Current 和测试的 bit、文件字节、kbps、Y/U/V、CPU 秒数及重建指纹。开发范围与 P1 附加验证分列 |
| [CTU 代价](balance.csv) | dRate 为实发差，dEst 为估计差，dD 为失真差，dDeq 按乘子换算，dCost 为存储的目标差，dbf 另列，mixed 为实发差加局部失真换算。后者不等于最终质量指标 |
| [覆盖](cover.csv) · [格点与旋转](geometry.csv) · [入口](pulses.csv) | 四段非零亮度块 16724 个。缩放 1 至 4 分别为 7/8、9/8、3/4、5/4，5 至 8 为 2×2 内交叉位置正负 45 度、正负 22.5 度的整数近似。K8 只对候选自身非零数至少 8 收一位。价格均为筛查估计 |
| [P1 实际入口](local.csv) | total 行是非重叠计费范围，其他是标签或条件子集。fixed 与 paired 对应真实搜索失真下固定原字与共同候选重选，rawOld 和 raw 为滤波前对照。dD 和 dR 为新减原，paired 取节省方向，Geq 已扣规则及 SPS |
| [U1 各方向](angular.csv) · [分组耦合](partition.csv) | 动作编号见报告第 6 节。13 是浮点能量归一化诊断。low、medium、high 按名义相对价格 0.25、0.37 划分。四档校验的 pay 含试验性三位特征编号和四个动作编码，与最终语法费用分开 |
| [候选与规则](programmable.csv) · [收费前可选空间](ceil.csv) | 15062 个首帧块。C++ 的 1、2、3、4、6 对应 8、10、11、12、14。树列前缀 b 用于保留原位数。g 是扣费前等效节省，pure 是格点净贡献，combined 含原格点重选。lo、hi 用逐块极值给出保守范围 |
| [消融](ablation.csv) · [类型贡献](spatial.csv) · [换 QP](transfer.csv) | direct 只保留固定叶，cells 只保留双类叶和恒等。root 不空间细分，ctu 最细至 CTU。IBC 与各变换类交叠。全为冻结入口 |
| [构建](verifyBuild.csv) · [回退](tiny.csv) · [解码](decoder.csv) | 两版本独立解包后复核，宏 0 在 128×128 合成样本核对。decoder 的 False 为宏 0 主动拒绝不识别的实验语法 |
| [计时](time.csv) · [中位数和范围](timing.csv) | 宏 0 对应 version 0，候选对应 1。同核交替，轮次 −1 预热，0 至 3 计入 |
| [P1 文件](srcP1.csv) · [U1 文件](srcU1.csv) | 与独立工作树 Current 的指纹差异。version.h 为构建生成的版本文件，统计生命周期修正对两包相同 |

所有四点筛查均为两个片名各两档 QP。P1 另有 BQMall 137、Johnny 333 的 QP32 三帧点。U1 原生仅两片各 QP37。未计算任何分量或加权 BD-rate。
