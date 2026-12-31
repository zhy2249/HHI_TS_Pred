from materials_run import *
p=project/'docs/experiments';d=p/'results/atg_tq6_pd';d.mkdir(exist_ok=True)
for name in ('catalog scope ra_scope audit detail_frames stability grid basis matched_summary readout bounds prior sign_cv quant circle').split():
 shutil.copy(here/(name+'.csv'),d)
synced(d/'README.md','''# TQ6-PD　只读诊断和代理代价

[研究报告](../../atg_tq6_pd/README.md) · [输入、模式与恢复指纹](catalog.csv) · [LB 范围](scope.csv) · [RA 范围](ra_scope.csv)

原重训练 Current。LB_HIGH 七个窗口类型中六条三帧码流、两条 32 帧码流，另有 RA_HIGH 一条 33 帧码流。共 9 个既有点、115 帧，时间步长 1，输入 8 位、输出 10 位。包含原参数集、排除前后缀 SEI。所有原码流全帧 MD5 及 YUV 摘要通过。三帧窗口使用 QP27、37 或 32，较长窗口仅 QP32。未编码候选，无新码率、PSNR、四点 BD-rate、单 QP 替换或时间结果。台账不混入正式曲线。

| 窗口 | 起点 | 原码量 bit | 适用 TU | 触发 | 代理节省 % | 相位对照 % |
|---|---:|---:|---:|---:|---:|---:|
| LB KristenAndSara 32 帧 | 448 | 212808 | 672 | 38 | 0.02056 | 0.00475 |
| LB PartyScene 32 帧 | 320 | 586424 | 2386 | 183 | 0.04333 | 0.02525 |
| RA PartyScene 33 帧 | 96 | 1049336 | 4896 | 257 | 0.02424 | 0.01602 |

- [格点复核](grid.csv) · [原选可分离基型](basis.csv) · [单轴旋转机会](circle.csv) · [显式角度组内静态分布界](bounds.csv) · [跨片先验](prior.csv)。
- [符号与幅值](sign_cv.csv) · [第一个非零级](quant.csv)。I 限首帧，P 为帧间，包含 B 图像上的帧间块。
- [全绑定](matched_summary.csv) · [终类读出](readout.csv) · [窗口明细](audit.csv) · [逐帧贡献](detail_frames.csv) · [定价敏感性](stability.csv)。static 为 111 触发，dense 为八类逐一绑定，ideal 为有限二分法同窗最优，train 为跨片选择。使用原选基型、原反量化中心、量化字可重选的前缀价格，正值为等效节省。完整含义与边界见主报告第 8 至 12 节。
'''.replace('LB_HIGH 七个窗口类型中','LB_HIGH 有'))
synced(docs/'README.md','''# TQ6-PD　预测分歧驱动的自适应变换空间

[结果与观测范围](../results/atg_tq6_pd/README.md) · [此前的共享表示理论](../atg_tq6/README.md)

**本次只做理论推导和离线分析。建议优先核对由预测微位移生成方向、由三个量化奇偶位共同触发的一次反射。** 直接使用 L0 与 L1 分歧的覆盖较窄。同样的稀疏规则在两个 LB 窗口和一个 RA 窗口等效节省依次为 0.00421%、0.01174%、−0.00077%。构造位移方向得到 0.02056%、0.04333%、0.02424%。这部分还包含隐式重排量化表示的收益，超过同功率相位对照的部分约 0.008～0.018 个百分点。

判断口径为固定原路径的基型、TU 和入口预测，按可分离近似变换、四状态反量化中心和独立前缀代理费用重新求最优。局部率失真费用未使用真实 CABAC，也未覆盖原编码器滤波失真、模式重选和传播。正数为等效节省，不能换写成负号 BD-rate。用户仅授权少量已有 Current 码流的只读观察，未改动发布源码或编码新序列。

## 研究材料

- [共享信息的时刻与决策价值](01_research.md) · [原码流与覆盖](02_inputs.md) · [方向和平面](03_geometry.md)
- [固定量化字的边界](04_units.md) · [重新量化的连续角度界](05_sweep.md) · [角度信令与分布上界](06_message.md)
- [符号置信度及量化不确定性](07_sign.md) · [四状态与终类](08_dq.md) · [逐层恢复约束](09_ablations.md)
- [隐式反射构造](10_rule.md) · [定量判断与反例](11_results.md) · [敏感性及后续条件](12_conclusion.md)

本轮 PDF 和复算包独立交付。TQ6-PD-materials.zip 解压后运行 python3 verify.py，使用标准库复算块级统计和六个实例。导出的中间统计、局部算例和数学程序不属于发布版源码。没有构造正式新实验开关。

## 给脚本窗口的实验需求

1. 轮次与源码　TQ6-PD，文档分支 codex/atg-tq6，沿用上一轮冻结工程的重训练回退身份。仅核对已登记诊断。
2. 方法与顺序　只读 Current。CABAC_RETRAINED_INIT 为 1，JVET_BJUT_ATG_E10、JVET_BJUT_TQ5、JVET_BJUT_TQ6 全部为 0。反射和对照均为数学读出，无候选程序。
3. 对照与通道　以同一入口同一费率模型的原选基型最优代价为对照。分开位移、双向、相位对照和三位全绑定读出。
4. 测试矩阵　以[九项清单](../results/atg_tq6_pd/catalog.csv)为限。LB 三帧 RaceHorsesC 160、FourPeople 448 各 QP27/37，BQMall 137、Johnny 333 各 QP32。LB 32 帧 PartyScene 320、KristenAndSara 448，RA 33 帧 PartyScene 96，均 QP32。
5. 程序与产物　复算包验证即可。核对原码流指纹、解码重建、方向覆盖、代价及负例。未授权启动新编码、正式计时或服务器任务。
6. 写表与回传　只记录局部等效变化。列明未覆盖的双向光流、非分离变换和零残差人口，不补点、不计算 BD-rate。
7. 本轮验收　已完成本地核对，无新增脚本运行任务。若进入真实 CABAC 价格验证，需另立规格。
''')
def insert(f,anchor,line):
 t=(p/f).read_text()
 if line not in t:
    assert t.count(anchor)==1
    synced(p/f,t.replace(anchor,line+'\n\n'+anchor))
insert('README.md','- 2026-12-20 · [TQ6 共享信息表示','- 2026-12-21 · [TQ6-PD 预测分歧驱动的自适应变换空间](atg_tq6_pd/README.md) · [只读观测和代理代价](results/atg_tq6_pd/README.md)')
insert('results/README.md','- [TQ6 共享表示','- [TQ6-PD 已有码流诊断与方向选择价格](atg_tq6_pd/README.md)')
for name in ['TS_Predictor_Results_Ledger.md','TS_Predictor_Experiment_Log.md']:
 anchor='## 2026-12-20 · TQ6 共享信息表示与跨模块重建'
 body='''## 2026-12-21 · TQ6-PD 预测分歧驱动的自适应变换

[诊断清单](results/atg_tq6_pd/catalog.csv) · [代理结果](results/atg_tq6_pd/README.md)。只读重训练 Current，LB_HIGH 六条 3 帧及两条 32 帧、RA_HIGH 一条 33 帧，合计 115 帧。逐帧 MD5 和重建指纹通过。没有候选实际码率、分量 PSNR、BD-rate 或计时，不增加正式曲线，不补点。'''
 if 'Log' in name:body+='\n\n[分析与交接](atg_tq6_pd/README.md)。强制把八个奇偶类逐一指定给八个角度时，表示约束抵消大部分局部收益。改为三组全奇才反射，按原选可分离基型、四状态反量化和前缀费用测得等效节省 0.02056%、0.04333%、0.02424%。符号边界代价和量化不确定性尚无一致的帧间增量。优先核对真实 CABAC、整数重建和符号费用。'
 insert(name,anchor,body)
 t=p/name;synced(t,t.read_text().replace('最后更新于 2026-12-20。','最后更新于 2026-12-21。',1))
for wd in [docs,d]:
 for f in wd.iterdir():
    s=f.read_text()
    assert '/home/' not in s and '/mnt/'not in s and '/tmp/' not in s
    if f.suffix=='.md':
        for link in re.findall(r'\]\(([^ )]+\.\w+)\)',s):assert (wd/link).exists(),link
print(len(list(docs.iterdir())),len(list(d.iterdir())))
