from report_data import *
import shutil
rootd=D.parent
baseD.mkdir(parents=True,exist_ok=True)
for v in ('catalog roster reuse compact early_hist early_short entropy bin_sum_short scores_short pricing_short cascades byframe').split():shutil.copy(F8/(v+'.csv'),baseD)
synced(baseD/'README.md','''# SIR-A　共享信息表示分析数据

[分析和交接](../../atg_sir_shared/README.md) · [原记录目录](../atg_tq6_pd/README.md) · [输入和归档身份](catalog.csv)

本轮未重新编解码。输入为 9 条已有重训练 Current 记录，共 115 帧。六条 LB_HIGH 三帧窗和三个 QP32 较长窗口保留独立用途。普通路径仅用可对齐的已记录亮度样本。没有候选码流、正式 BD-rate、单 QP 替换、补点或新增软件计时。此前 TQ6-PD 的逐帧校验状态沿用存档。每种起点及帧数见[观察人口](roster.csv)。

| 长窗与起点 | 原码量 bit | 适用 TU | 3 位价格的换价 % | 改选 % | 联合 % |
|---|---:|---:|---:|---:|---:|
| LB KristenAndSara 448，32 帧 | 212808 | 366 | −0.001811 | 0.002620 | 0.000809 |
| LB PartyScene 320，32 帧 | 586424 | 1624 | 0.015763 | 0.001281 | 0.017044 |
| RA PartyScene 96，33 帧 | 1049336 | 2588 | 0.005458 | 0.001346 | 0.006804 |

正值为局部等效节省。主表为基准和试验均允许同样动作、动作槽价格相同的三位系数读出对照，RA 采用两个 LB 窗口拟合。原码量用于归一化。另有只用 KristenAndSara 拟合 RA 以及非默认额外 4 bit 的对照。

- [普通查询和复用数](reuse.csv) 收录六个短窗的 sigCtxIdAbs 计数，合计 138,364 次，其中 35,094 次位于每组的最后三个待处理位置。完整行缓存与三位置检查范围重叠。
- [多任务分组](compact.csv) · [活动直方图](early_hist.csv) · [不同信息来源](early_short.csv)。bi 为双列表，N 为合格 TU 观察事件，other 为 SBT 或变换类型事件，larger 为出现幅值至少 2，energy 为归一化预测误差测试。量纲为 bit/事件，未进入码流统计。
- [名义费用](bin_sum_short.csv) · [跨片统计](entropy.csv)。仅比较显著性和第一个大于标志。raw、w1、p3 为 Current、W1、J3-Add，change 相对共同校准，vs_logged 相对原概率行。
- [按类固定动作](scores_short.csv) · [统一计价](pricing_short.csv) · [按图像计价](byframe.csv) · [分阶段更新](cascades.csv)。byframe 各项为等效 bit，其余主值按总码量转为百分比。wire 为七类，mass、total 为截到 3 或 6 的邻域和，prior 为早期邻域诊断，density 为前段非零数截到 6。noParty 排除同片名，dummy 是不可部署的错位对照。
''')
synced(D/'README.md','''# SIR-A　预测、变换、量化与熵编码的共享信息表示

[逐项数据](../results/atg_sir_shared/README.md) · [TQ6](../atg_tq6/README.md) · [预测分歧分析](../atg_tq6_pd/README.md) · [E10 独立信息源](../atg_e10/01_sources.md)

**建议分阶段复用信息。** 在入口判断残差活动，在扫描阶段保留精确截断和、非零数与方向，在同一可达上下文内复用候选价格。已有证据支持共享统计和有限预测状态，未发现一个固定分类器能稳定提高四个模块的压缩效率。

本轮为此前材料的离线分析，没有修改编解码工程、模型或正式目标，也没有执行新编解码。原始输入保留。三窗的 3 位地址计价合计等效节省分别为 0.00081%、0.01704%、0.00680%。其中重新选择量化路径、预测修正、变换的作用分别为 0.00262%、0.00128%、0.00135%。原价格变化可以为负，报告逐项处理。所有点都不是实际 BD-rate。

## 报告章节

- [1 方向优先级](01_question.md) · [2 成本与共同划分](02_theory.md) · [3 时序和接口](03_timing.md) · [4 样本口径](04_data.md)
- [5 入口活动](05_early.md) · [6 共同与独立读出](06_compact.md) · [7 精确复用](07_taps.md)
- [8 价格生成](08_price.md) · [9 加强对照](09_matched.md) · [10 改选分解](10_joint.md) · [11 例子和限制](11_limits.md) · [12 后续判断](12_next.md)

独立交付 SIR-A.pdf 和 SIR-A-materials.zip。在资料包目录执行 python3 verify.py，可在没有媒体和编解码程序的情况下复核所附表格、打包恒等式、状态压缩、逐块改选分解以及数值实例。未提供新的候选工程。资料包不附带原始视频、码流或完整逐事件轨迹。

## 给脚本窗口的实验需求

1. 轮次与来源　SIR-A，文档分支 codex/atg-tq6，复用上轮 TQ6-PD 和 TQ5 存档。
2. 方法与顺序　Current 使用重训练回退，旧 W1 和 J3-Add 仅用于已记录概率行对照。主计价先固定决定，后放开量化、预测和变换。无候选开关。
3. 对照与通道　短窗比较原概率行及同校准读出，长窗在相同假设下直接比较两套价格。两种范围不合并。
4. 矩阵　仅[九项清单](../results/atg_sir_shared/catalog.csv)。LB 三帧 RaceHorsesC 160 和 FourPeople 448 用 QP27、37，BQMall 137 和 Johnny 333 用 QP32。长窗 LB 32 帧 KristenAndSara 448、PartyScene 320 和 RA 33 帧 PartyScene 96，均为 QP32。
5. 程序及产物　交付包 verify.py，核验操作数、读出对照、价格与逐项贡献。保留数据指纹和原始观察范围。
6. 写表与回传　计数、对数损失和等效价格分列。没有本轮 BD-rate，不写正式工作簿，不设补点。
7. 验收　现阶段离线复核已完成。无新增服务器排队、全帧、候选构建或视频测试任务。
'''.replace('计价合计等效','计价联合等效'))
def before(filename,anchor,section):
 f=rootd/filename;x=f.read_text()
 if section in x:return
 assert x.count(anchor)==1,(filename,anchor)
 synced(f,x.replace(anchor,section+'\n\n'+anchor))
before('README.md','- 2026-12-21 · [TQ6-PD 预测分歧','- 2026-12-21 · [SIR-A 共享信息的时序、计算与改选价值](atg_sir_shared/README.md) · [离线分析数据](results/atg_sir_shared/README.md)')
before('results/README.md','- [TQ6-PD 已有码流','- [SIR-A 共享状态的查询计数、对数损失和等效价格](atg_sir_shared/README.md)')
needle='## 2026-12-21 · TQ6-PD 预测分歧驱动的自适应变换'
intro='''## 2026-12-21 · SIR-A 共享信息表示

[归档来源](results/atg_sir_shared/catalog.csv) · [明细与口径](results/atg_sir_shared/README.md)。离线复核旧的 9 条重训练 Current 记录，LB_HIGH 六条 3 帧、两条 32 帧及 RA_HIGH 一条 33 帧，合计 115 帧。仅有操作计数、对数损失和代理代价。未重新编解码，未产生候选码率、分量 PSNR、BD-rate 或计时结果，未补点。'''
before('TS_Predictor_Results_Ledger.md',needle,intro)
before('TS_Predictor_Experiment_Log.md',needle,intro+'''

[推导、验证和交接](atg_sir_shared/README.md)。六短窗 138,364 次普通系数邻域重构与记录一致。四行局部缓存在分析范围内可减少原始系数逻辑取值 26.71%，需要另付缓存读写。三个长窗按三位地址共用价格，实际改选的局部等效价值约为 0.00128%～0.00262%。仅属相同可达集合中的理论比较。保留精确统计和入口残差活动，暂不推荐新增直接控制四个模块的统一分类器。''')
for dr in [D,baseD]:
 for f in dr.iterdir():
    data=f.read_text();assert not any(term in data for term in ['/tmp/','/home/','/mnt/','http://','PRIVATE KEY'])
    if f.suffix=='.md':
        for target in re.findall(r'\]\(([^() ]+)\)',data):
            assert (dr/target).exists(),target
print('checked',D.name,len(list(D.iterdir())),len(list(baseD.iterdir())))
