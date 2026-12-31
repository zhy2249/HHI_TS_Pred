from ledger5 import *
def core():
 versions=load(V/'versions.json')
 full,src=versions['packages']
 assert sha(U.parent/full['name'])==full['sha256']and sha(U.parent/src['name'])==src['sha256']
 header=f"""# TQ5　基于统一信息表示理论的熵编码计算复用与跨模块协同优化

[确认的七节原文](../../external_inputs/TQ5.md) · [完整数据](../results/atg_tq5/README.md) · [构建和复算](usage.md) · [上一轮结果与材料](../atg_tq4/README.md)

## 主要结论

"""
 toc="""## 数学和算法

1. [问题与原有理论](01_question.md)
2. [直接概率读出及限制](02_diagnostics.md)
3. [共享信息的价值判据](03_theory.md)
4. [由条件统计生成动作](04_rule.md)
5. [编解码流程、可用时刻和身份](05_algorithm.md)
6. [整数实现与反例](06_integer.md)
7. [局部费用](07_measure.md)
8. [32 帧检查](08_transfer.md)
9. [F3 反馈](09_feedback.md) · [条件信息归因](09a_information.md)
10. [去标记闭环对照](10_control.md)
11. [复杂度和存储](11_hardware.md)
12. [一致性验证](12_protocol.md)
13. [技术判断和下一步](13_decision.md)

## 实验工程

以下包在独立本地研究目录交付。文档分支只含研究记录和小型派生结果，分支内的原始工程源码没有切换为 TQ5。沿用 CabacModelTraining Z1 集成版，冻结模型及查找表不变。GCC 11.4，CMake 3.22，Release，LTO 关闭。

"""
 toc+=table(['文件','项数','SHA-256'],[[f['name'],f['files'],'`'+f['sha256']+'`']for f in [full,src]])
 toc+="""

全工程包内从 HHI 根目录按 make -j 编译。源码包从 source 目录开始，配套父版为 CabacModelTraining Z1 集成工程。默认使用 J3-Add 加 F1。若核查最重要的反馈结果，在独立工程中将 JVET_BJUT_ATG_E10 设为 3，JVET_BJUT_TQ5 分别设为 0、3、5。重新编译，在码流和启动输出上核验身份。只替换源文件不会自动改变已有程序。对照的原始 Current 保持 CABAC_RETRAINED_INIT 为 1，关闭 E10 和 TQ5。

## 给脚本窗口的实验需求

1. 轮次与源码　TQ5，研究文档分支 codex/atg-tq5。以本页归档指纹和 [宏表](usage.md) 为准。
2. 方法与顺序　Current、W1、J3-Add、J3-Add 加 F1 至 F5。W1 只加测 F1。按数据索引的实际对照组合复核，不做全组合。
3. 对照与通道　原始重训练 Current 为统一基线。额外收益只同对应熵模型直接比较。分开 LB3 原生反馈和 LB32 固定路径。
4. 测试矩阵　QP22、27、32、37。LB3 为 RaceHorsesC 160、FourPeople 448，LB32 为 PartyScene 320、KristenAndSara 448。每个对照各 8 点。BQMall 与 Johnny 两点和 128×128 裁剪只作局部或一致性复核。
5. 程序与产物　核验私有标识、位数、原生重建、码流内 MD5、交付 YUV 的分量 PSNR、编译和版本身份。对 F1、F2、F4 独立核对输出和保留参考。
6. 写表与回传　保留全部直接比较和逐点明细，分别汇总三个分量与 6:1:1。局部等效费用不进入主表，未测内容不补点。
7. 本轮验收　本地有针对性的短窗研究已完成。无新增正式全帧、服务器或批量排队任务。
"""
 return header,toc
if __name__=='__main__':
 header,toc=core()
 synced(V/'start.txt',header+toc)
