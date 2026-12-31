from records import *
def report():
 s=csvread('summary.csv');comp=csvread('comparison.csv')
 sumview=overview(s)
 package=load('kit.json')
 assert sha(W.parent/package['zip'])==package['sha256']
 allr=csvread('held_points.csv')
 assert all(float(x['delta_rate_pct'])<0 for x in allr)
 assert len(comp)==36 and all(float(q['gap_pp'])>0 for q in comp)
 assert all(max((q for q in comp if q['config']==cfg and q['group']==g),key=lambda x:float(x['direct_vs_M1_pct']))['sequence']=='BasketballDrill' for cfg in ('LB','RA')for g in ('1','2','3'))
 table2=table(['配置','方法','留出与训练内之差 / 百分点','留出保留训练内收益','留出直接对训练内','留出直接对 M1','假设同标识时对 M1 恢复率'],[[t['config'],t['algorithm'],'%+.4f'%float(t['inside_gap_pp']),pr(100*float(t['held_bd_611_pct'])/float(t['inside_bd_611_pct'])),display(t['direct_vs_inside_pct']),display(t['direct_vs_M1_pct']),pr(t['equal_id_recovery_pct'])]for t in s if t['slice']=='union'])
 text=f"""# CabacModelTraining Z1 两折交叉验证

[并集与三组对照 CSV](../results/cabac_model_cv2/out_of_fold.csv) · [逐片与分量](../results/cabac_model_cv2/README.md) · [留出逐 QP](../results/cabac_model_cv2/held_points.csv) · [Z1 使用说明](../cabac_model_zero/usage.md)

## 两折的测试结果并集

**按片名留出后，组 3 J3-Add 的实际节码最多，LB 七片 −1.8965%，RA 五片 −1.1776%。** 对同窗口的各组 M1 原表，LB 三组均保留约 94% 的收益。RA 组 2 保留 98.59%，另两组约为 81% 和 84%。144 个留出点均比 Current 节码。两次训练各得一套模型。合并值是现有结构在本次分组下对未参与权值拟合片名的泛化估计，不能当成一套部署权值的实测成绩。

{sumview}

上述 BD-rate 均为相对重训练 Current 的 6:1:1 四点短窗结果。先按片名分别对 Y、U、V 在共同质量区间积分对数码率，再算 (6Y+U+V)/8。每个片名只取对面训练模型的结果，所有片名权重相等。LB 并集为 (3 × I 训 II 测 + 4 × II 训 I 测)/7，RA 为 (3 × I 训 II 测 + 2 × II 训 I 测)/5。两种配置分别报告。恢复率是同一范围的留出并集均值除以冻结 M1 均值。完整数据中另列四条 C 类在两种配置上的结果。

## 如何判断过拟合

对每条片名同时测两个模型。第一项取没用过这条片名的模型，第二项取在该片同一窗口拟合过的模型。表中的差为第一项相对 Current 的 BD-rate 减第二项相对 Current 的 BD-rate。直接比较则重新对两个模型的率失真曲线积分。

{table2}

- 36 条四点曲线的训练内表现都优于留出表现。两者使用相同的额外标识。训练内测的正是拟合样本，结果偏乐观。两折全部训练数据也同时换了，无法从这组比较中拆出记忆单个片名的因果效应。
- 对照冻结 M1，BasketballDrill 在三组、两配置中都是留出损失最大的片名。组 3 留出直接相对 M1，LB 为 +0.5031%，RA 为 +0.6048%。但按相同 Z1 训练方法比较训练内和留出，LB 组 1、组 3 差距最大的是 RaceHorsesC，分别为 0.339 和 0.491 个百分点。RA 三组差距最大的都是 BasketballDrill。Johnny 在组 2 的 LB 上差距约 0.321 个百分点，在组 1 的 LB 上仅 0.070。不能单按原训练帧数判定过拟合程度。
- 本次 RA 的 BasketballDrill、PartyScene 正是 [M1 组 1 和 3 原微调](../atg_e10_mixed/selection.md)的两个完整四点窗口。两片同时归入 I，II 训 I 测对原表的恢复率分别为 71.69% 和 73.97%。反向的三个 RA 片名则分别为 97.15% 和 94.52%。这两折的片名、运动、帧内周期也不同。组 2 未做该轮 RA 微调。原版训练历史和同窗重合会影响恢复率，故将训练内对照、M1 对照和对 Current 的绝对节码分列。
- 保留了历史表结构、地址判断、缩放和校准规则。Z1 默认正则系数也有历史开发数据来源，包括 RaceHorsesC。所有片名在此前研发阶段均有使用记录。此次片名隔离仅对新增权值训练严格成立。若研究结构本身的泛化，还需在每折内部独立重训教师、重新寻找特征和阈值，并在独立片名上验证。
- 主口径包含实际 SPS 和防竞争字节，按工程定义不计前后缀 SEI。M1 每份 SPS 相对 Current 增加 24 bit，新权值还带 64 bit 指纹。RA 的 Johnny 与 RaceHorsesC 各有两份 SPS。假设去掉额外指纹仅用于分析短窗对标识开销的敏感度，不作为达标依据。

## 分组和数据边界

| 折 | LB_HIGH 32 帧及起点 | RA_HIGH 33 帧及起点 | 训练点和帧次 |
|---|---|---|---|
| I | BasketballDrill 64、PartyScene 320、FourPeople 96、KristenAndSara 448 | BasketballDrill 192、PartyScene 96 | 24 点，776 帧次 |
| II | BQMall 64、RaceHorsesC 32、Johnny 64 | BQMall 256、RaceHorsesC 128、Johnny 64 | 24 点，780 帧次 |

QP22、27、32、37，步长 1，NumSignPred 4，8 位 4:2:0 输入，10 位重建。RA 四条 C 类用 Class C 配置，RaceHorsesC 帧内周期为 32，另三条为 64。Johnny 用默认周期 32。复用可完整核验的已有四点码流。RA 的 FourPeople、KristenAndSara 缺少完整四点，未纳入，未以缺点推算。帧次含不同 QP 的重复。选择该拆分以配平每折的可用配置与序列组合数，将原来 LB 训练占比最大的 BasketballDrill 和 Johnny 分开，并使两折都含 C、E。每折用两个配置混合训练一套表，不设置运行时配置切换。

训练前在 [lock.json](../results/cabac_model_cv2/lock.json) 固定 48 个输入、两折清单及原有 Z1 参数。每组在 38 个输入上复用已核验采集轨迹，其余 10 个从原 Current 码流采集。训练清单不含对面任何片名。仅 train 数据参与配平和求解。按语法组独立从静态零分开始，使用 --balance-labels、ridge 2、smooth 180、6 轮连续和 1 轮整数更新，无额外验证筛选或测试后调参。六个模型全部冻结后才开始候选评分。组 2 的反馈由各模型自己的预测行驱动。

## 实测与一致性

- 独立 Current 解码器复查 48 点和 1556 帧次。用原始信号区间、历史码流指纹和逐帧哈希校验来源。每条曲线的四个点都有实测对应，未补点。原始编码输出取十六进制 PSNR 复原并与汇总核对。
- 固定 Current 决策，按原路径逐字节恢复输入，再按候选实际整数概率产生完整实验码流。每项均以普通解码器检查启用标识、逐帧三分量 MD5 和完整 10 位 YUV 的 SHA-256。留出 144 点共 4668 帧次，另有冻结 M1 和训练内各 144 点。三者合计 432 项、14004 帧次，与对应 Current 的重建逐样本一致。PSNR 使用同一重建数值。主表没有重新运行全部编码搜索。
- 两方向另用 RaceHorsesC 与 BasketballDrill 从源画面左上角 (352,176) 取 128×128 区域，QP37，LB9 三组和 RA41 组 3。原生测试仅检查实现，RA 使用默认帧内周期 32。八条候选共 136 帧次，均与 Current 重建一致，原生编码和重放码流逐字节相同。两条 RA 从第二份 SPS 起各 9 帧通过，错用另一折权值全部拒绝。未开展正式全帧或服务器实验，不用并行验证时间评价解码速度。

## 复算和模型身份

保留原版源包和默认权值。文档分支为 codex/atg-training-zero。训练器来自 CabacModelTraining-Z1-HHI.zip，SHA-256 为 `b08a778587c4a71c6269c165e9a1f72fbeb96f86bf0ba0f20dcc1856abe09296`。本地另存 {package['zip']}，SHA-256 为 `{package['sha256']}`。其中 I 和 II 按训练折命名，含三组合并模型、清单与命令。模型不随文档上传。复现某一折时，将对应文件置于独立副本的 source/Lib/CommonLib/E10ModelWeights.inl。设置 TypeDef.h 的 JVET_BJUT_ATG_E10，宏 0 回退 Current，1 纯时域，2 无新增时域，3 纯加性联合。按 make -j 构建，核对 [指纹](../results/cabac_model_cv2/versions.csv)。严禁根据测试表现择优拼接两套权值。

## 给脚本窗口的实验需求

1. 轮次与源码　CabacModelTraining-Z1-CV2，沿用上列完整工程、本地权值包和 codex/atg-training-zero 文档。
2. 方法与顺序　固定 1、2、3 组，各跑 I 训 II 测和 II 训 I 测。训练内与 M1 只做对照。版本和构建标识见 [catalog.csv](../results/cabac_model_cv2/catalog.csv)。
3. 对照与通道　原始重训练 Current，复用锚点清单，LB_HIGH 与 RA_HIGH 分开。
4. 测试矩阵　[plan.csv](../results/cabac_model_cv2/plan.csv) 限定 48 个输入和归属，四 QP。每组 28 个 LB 和 20 个 RA 留出点，合计 144 项。
5. 程序与产物　CabacModelCollect、CabacModelTraining、原生编解码器，检查模型指纹、重建及实际计费比特。
6. 写表与回传　按留出折取并集，按片名等权，保留分量、6:1:1、逐点与替换诊断，训练内和原表另列。
7. 本轮验收　本地交叉测试已完成。仅供复核，未授权启动正式全帧或服务器队列。
"""
 synced(doc/'README.md',text)
 add('TS_Predictor_Experiment_Log.md','## 2026-12-20 · CabacModelTraining Z1　固定查找表从零训练','''## 2026-12-20 · CabacModelTraining Z1 双向跨片验证

[报告和交接](cabac_model_cv2/README.md) · [留出并集](results/cabac_model_cv2/README.md)。两折各使用 24 个片段点，从零训练三组权值。按片名合并对面模型的结果，组 3 在 LB 七片、RA 五片相对 Current 分别为 −1.8965%、−1.1776%。36 条曲线均有训练内优势。历史模型结构未重训，结论限于固定结构的权值泛化。同一片名的 QP 与配置在本轮不跨折，未启动正式全帧测试。''')
 print('saved',doc/'README.md')
if __name__=='__main__':report()
