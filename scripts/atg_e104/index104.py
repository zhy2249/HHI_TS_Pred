from paper104 import *
token='atg_e104_20261218'
def update(name,v):
    path=D/name
    head=subprocess.check_output(['git','show','8ac0699:docs/experiments/'+name],cwd=W,text=True)
    before=re.sub('<!-- E104 begin -->.*?<!-- E104 end -->\n\n','',path.read_text(),flags=re.S)
    assert before==head,(name,'unexpected external edits')
    previous='<!-- E103 begin -->'
    assert head.count(previous)==1
    write(path,head.replace(previous,'<!-- E104 begin -->\n'+v.rstrip()+'\n<!-- E104 end -->\n\n'+previous))
def tables(groups,center=''):
    return tab(['资料','逐点','分量和加权','平均','单点替换'],[[label,*[f'[{caption}]({center}{pre}{key}.csv)'for key,caption in [('points','码率及 PSNR'),('curves','逐片'),('means','分组'),('qp','QP')]]]for label,pre in groups])
def result_index():
    write(trial/'README.md','''# E10.4　拟合样本、重放与消融

[样本清单](cases.csv) · [基准及配置指纹](identity.json) · [来源摘要](catalog.json)

各目录保留 CE32、开发窗 CE3 和旧窗 alt3、alt32 四类结果。主组不含 B。表中别名对应离线技术条目，只有在 Core 登记并逐流验证的候选可以称为原生解码核验。`qp.csv` 用单个测试 QP 替换参考点检查曲线敏感性，不是单点 BD-rate。
 
'''.replace('\n \n','\n\n')+tables([(q,q+'/')for q in phases])+'\n[有限预算的收益及上界](Price/bounds.csv)。每组目录还包含 `segments.csv`，记录首帧、后续帧及头部开销。\n')
    write(top/'README.md','''# E10.4　相同输入条件下的直接比较

[十二个原生版本](registry.csv) · [来源](catalog.json) · [WPP 与 Tile](WPP_Tile.csv)

'''+tables([('候选与 Current','primary_'),('含 W1、E2 等直接对照','compare_'),('E85-H 仅两片','partial_'),('B 类历史窗','ClassB_'),('预留时间位置','cross_')])+'''
- [语法族区间费用](families.csv)、[原有方法](prior_families.csv)、[访问流量](traffic.csv)、[实际首帧与后续位数](segments.csv)。
- [两段观测](contacts.csv)、[实际查询](rom/queries.csv)、[菜单选项](menu_options.csv)。`choices` 中保存各预算下每族的最终选项。
- [逻辑布局](rom/summary.csv)、[软件数据](rom/measure.csv)、[访问字节](rom/loads.csv)、[动态状态](rom/abi.csv)、[实际活动分布](rom/bit_counts.csv)。
- `maps` 按版本保存谓词、字段、公式和原始输入的对应关系。`rom` 同时给出 E10.2、E10.3 资料，便于交叉核对。
- 每个主程序的 `版本_decoded.csv` 包含每流输入、程序、样本和逐帧验证计数。[B 类](ClassB_decoded.csv)和[新位置](cross_decoded.csv)单列。并发解码日志的 CPU 列仅供诊断。解码速度用 Final 目录的同核计时。
''')
    pay=M/'RDO'
    write(pay/'README.md','''# E10.4　编码决策专项

[原始点](points.csv) · [逐片](curves.csv) · [合成](means.csv) · [帧哈希](frames.csv) · [来源](catalog.json)

主参考为原始重训练 Current。J1 保持决策并做整数重放和原生解码。J1R2、J1R3 分别为全步、半步原生闭环。RaceHorsesC 从 224 帧起，FourPeople 从 512 帧起。三帧四点，未补点。

[影子比较](shadow.csv) · [不改决策的两点](checks_1.csv) · [全步](checks_2.csv) · [半步](checks_3.csv)

[另用 L1 的前缀分析](decisions.csv) · [三候选界](result.json) · [整数与动态规划检查](numerical.json) · [Lean 编译记录](lean.txt)。前缀费用为区间条件下的误差统计，不是反馈后的实际码率。
''')
    write(fin/'README.md','''# E10.4　原生编码与同核计时

[输入及冻结位置](native_scope.json) · [冻结版本](native_freeze_L1.json) · [资料摘要](catalog.json)

'''+tables([('Current 与 L1 新位置原生编码','native_')])+'''
- [各次 CPU 秒数](clock.csv) · [逐片逐 QP](per_point.csv) · [各类别与波动](time.csv)。主计时是 main，pilot、pressure 为不同阶段的四个压力点。
- [K2 复验登记](replica_design.json) · [两轮明细](replica_clock.csv) · [逐点与合并项](replica_points.csv) · [复验](replica_totals.csv) · [四轮综合](replica.json)。
- [两帧编码微测](serial.csv) · [微测汇总](enc.csv) · [相同构建选项](compilation.json) · [结构大小](resource_abi.csv)。
- [关闭宏](off_proof.json) · [解包重建](fromzip_ready.json) · [解包复编码](reencode.json)。
''')
    write(M/'README.md','''# E10.4　结果查询

[阶段报告与交付](../../atg_e104/README.md)

| 范围 | 记录 |
|---|---|
| [Core](Core/README.md) | 32 帧直接比较、十二版原生解码、B 类、新位置、资源与语法贡献 |
| [RDO](RDO/README.md) | 候选排序、原生决策反馈、多候选下界与验证 |
| [Final](Final/README.md) | L1 独立原生编码、CPU 时间、回退与交付复核 |
| [Trails](Trails/README.md) | 基准来源、59 个离线条目、等预算重训练与未选结构 |

固定决策和改决策分别记录。相同配置各分量独立积分，再取 6∶1∶1。没有正式全帧结果。
''')
def ledger():
    p=rows(top/'primary_means.csv')
    a=M/'RDO'
    def table(entries):
        return tab(['主方法','参考','范围','片数','Y','U','V','6∶1∶1'],[[x['method'],x['reference'],x['scope']+' '+x['category'],x['sequences'],*bdline(x)]for x in entries])
    title='## 2026-12-18 · E10.4　极简概率建模与编码决策一致性\n\n'
    info='原始重训练 Current，LB_HIGH，QP 22、27、32、37，步长 1，NumSignPred=4。Y、U、V 四点曲线分别积分，再按 6∶1∶1 合成。无补点，未进行正式全帧测试。\n\n'
    body=title+info+'### 固定路径 32 帧与原生解码\n\n每版主窗 28/28 点，4 条 C、3 条 E。CE 为七片等权。各版本另有开发与补充窗，详见 [Core](results/'+token+'/Core/README.md)。\n\n'
    body+=table([x for x in p if x['scope']=='CE32'])
    body+='### 冻结后复核\n\nL1 的新位置原生双端 8/8 点，三帧。历史 B3 两片共 8 点，B8 一片 4 点，固定路径重放与原生解码，分开统计。\n\n'
    body+=table(rows(fin/'native_means.csv')+[x for x in rows(top/'ClassB_means.csv')if x['method'] in ship and x['reference']=='Current'])
    body+='### 划分价格\n\n开发位置三帧四点，两个片名各自完整。J1 为固定路径重写，J1R2 和 J1R3 各自原生闭环。\n\n'
    body+=table([x for x in rows(a/'means.csv')if x['category']=='CE'])
    body+='[全量点表与来源](results/'+token+'/README.md) · [RDO 明细](results/'+token+'/RDO/README.md) · [新位置与计时](results/'+token+'/Final/README.md)。\n'
    update('TS_Predictor_Results_Ledger.md',body)
    update('TS_Predictor_Experiment_Log.md',title+info+'''在划分价格可由搜索状态重建的约束下，使用首接触和余段中点代替整边遍历。主窗 L1 为 −1.2145%，M4 为 −1.2161%。同样预算移除额外接触为 −1.1069%，完整遍历为 −1.2179%。两片未参与本轮选择的新位置 L1 原生平均 −1.0116%。J1 的划分全步、半步反馈分别回退 0.1270% 和 0.0600%，默认关闭。主计时 M4 为 104.204%，K2 为 101.946%，没有同一版本满足全部要求。K2 另做原矩阵同核复验。
 
'''.replace('\n \n','\n\n')+'[推导和技术结论](atg_e104/README.md) · [逐点复算](results/'+token+'/README.md)。')
    update('README.md','## E10.4　极简概率建模与编码决策一致性\n\n[阶段报告与交接](atg_e104/README.md) · [实验台账](results/'+token+'/README.md)')
    update('results/README.md','## E10.4　极简概率建模与编码决策一致性\n\n[实验记录与核验资料]('+token+'/README.md)')
def summary():
    write(d/'README.md','''# E10.4　极简概率建模与编码决策一致性

**七片压缩目标与低解码开销由不同候选达到。** 在 LB_HIGH 的 32 帧四点固定路径重放和原生解码中，M4 对重训练 Current 为 −1.2161%，解码 CPU 为 104.204%。冻结的 L1 为 −1.2145% 和 104.688%，两片三帧预留位置原生平均 −1.0116%。主组 K2 为 −1.0558% 和 101.946%。K2 追加计时单列。

| 章节 | 内容 |
|---|---|
| [一　数学基础](01_theory.md) | 划分价格的可恢复条件、有限空间采样、有效状态更新 |
| [二　候选价格与 RDO](02_rdo.md) | 最大环均值、实际区间、影子排序、闭环 |
| [三　算法](03_engine.md) | 地址和概率、状态、训练、资源约束 |
| [四　编码效率](04_results.md) | 原始基准、C/E、B 类、独立时间位置、消融 |
| [五　资源](05_hardware.md) | 存储、运算、硬件依赖及适用条件 |
| [六　计时](06_timing.md) | 主矩阵、压力点、追加验证及编码开销 |
| [七　交付](07_delivery.md) | 版本、宏、完整构建与回退、阶段问题和交接单 |

[实验数据索引](../results/atg_e104_20261218/README.md)。工程与研究材料在本轮隔离工作树 `runs/atg_e104_20261218/delivery/`。文档分支没有上传编码器和原始测试资料。当前未授权正式全帧编码或服务器正式提交。
''')
if __name__=='__main__':result_index();ledger();summary()

