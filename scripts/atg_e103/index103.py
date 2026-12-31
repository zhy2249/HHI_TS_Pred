from results103 import *
def patch(file,old,block):
    p=D/file
    original=subprocess.check_output(['git','show','2d80ca6:docs/experiments/'+file],text=True,cwd=W)
    assert original.count(old)==1
    add='<!-- E103 begin -->\n'+block.rstrip()+'\n<!-- E103 end -->\n\n'
    now=p.read_text()
    check=re.sub('<!-- E103 begin -->.*?<!-- E103 end -->\n\n','',now,flags=re.S)
    assert check==original
    anchor='<!-- E102 begin -->\n'+old
    assert original.count(anchor)==1
    write(p,original.replace(anchor,add+anchor,1))
def index():
    rate=rows(top/'primary_means.csv');nat=rows(fin/'native_means.csv')
    eligible=rows(top/'ClassB_means.csv')
    def matrix(v):return tab(['方法','范围','片数','Y','U','V','6∶1∶1'],[(x['method'],x['category'],x['sequences'],*[pct(x[k])for k in BD])for x in v if x['reference']=='Current'])
    main=[x for x in rate if x['scope']=='CE32'and x['method']in ship]
    token='atg_e103_20261218'
    write(trial/'README.md',"""# E10.3 拟合分割与候选重放

[样本清单](cases.csv)记录原始 Current 片段、码率、定位及摘要。[基准身份](identity.json)与[目录校验](catalog.json)可单独核实。Catalog 的 m7、m8 重复对照失效，修正见 Repeat。早期 305 号字段依赖未完全移除，严格重训见 Strict。各组条件差值不可相加。

各目录的 points 表为每点的实际重写码流和基准数值，curves 为各标题分量及加权曲线，means 为可用类别均值，qp 为只替换一个 QP 的积分，segments 为首帧与后续差额。主组 CE32 和旧 alt32、CE3、alt3 分开。

"""+'\n'.join('- '+m+'　'+' · '.join('['+k+']('+m+'/'+k+'.csv)'for k in ['means','curves','points','qp','segments'])for m in phases)+'\n')
    write(top/'README.md',"""# E10.3 逐点实验记录

[身份与模型](registry.csv) · [文件指纹](catalog.json) · [WPP 与 Tile](WPP_Tile.csv)

| 用途 | 逐点 | 曲线 | 平均 | QP 替换 |
|---|---|---|---|---|
"""+''.join(f'| {name} | [码率及 PSNR]({prefix}_points.csv) | [分量]({prefix}_curves.csv) | [汇总]({prefix}_means.csv) | [单点]({prefix}_qp.csv) |\n'for name,prefix in [('C/E 主窗及旧位置','primary'),('旧版直接比较','compare'),('B 类单列','ClassB')])+"""
- [语法分摊](families.csv)、[调用次数](traffic.csv)、[首帧及后续帧](segments.csv)、[实际模型和访问](rom/summary.csv)、[软件对象](rom/measure.csv)。
- [B 类原生解码](ClassB_decoded.csv)以及各版以编号命名的解码表用于核对 MD5 和重建 SHA-256。表中并发解码耗时只用于核验任务记录，性能使用 [Final](../Final/README.md) 中的同核交替实验。
- 运行宏开启时默认 profile=1，解码端通过 SPS 识别，关闭时为原始语法。候选计费包含信令，文件总比特列保留 SEI。每个主组方法七片四点，未测正式全帧。
- [W1 依赖表](maps/W1/comparisons.csv)、[仿射秩及信息量](maps/W1/rank.csv)、[影子价格](shadow.csv)、[打包容量](rom/summary.csv)。
""")
    write(fin/'README.md',"""# E10.3 独立位置和时间

- [预留时间位置](independent_scope.json)、[原生四点](native_points.csv)、[逐片分量](native_curves.csv)、[按组汇总](native_means.csv)、[单点替换](native_qp.csv)。两片三帧。[相同新位置对照 W1](cross_curves.csv)，W1 用整数重放与原生解码核对。原生作业使用进程检查点，计时另列。
- [重放逐字节核验](emissions.json)、[关闭宏](off_proof.json)、[解包重建](fromzip_ready.json)、[解包再编码](reencode.json)。
- [交替顺序和原始秒数](clock.csv)、[逐序列逐 QP 计时](per_point.csv)、[总计与波动](time.csv)。pilot、budget、matched、stress、equivalent 的行数、参考与对照各自独立。W1 为 E10.2，E2 为 E10.3。
- [串行编码核验](serial.csv)、[编码时间](enc.csv)、[对象净增量](resource_abi.csv)、[构建条件](resource_compile.json)、[有限区间](../Core/numerical.json)、[文件指纹](catalog.json)。
- [逐版源码标识与发行摘要](releases.csv)、[成本证书](certificate.csv)、[选项价格](tariffs.csv)、[同一新位置比较 W1](cross_means.csv)。
""")
    write(M/'README.md',"""# E10.3 短窗数据索引

原始重训练 Current，LB_HIGH，固定决策，QP 22、27、32、37。

1. [筛选与消融](Trails/README.md)保留开发范围和所有方案。
2. [冻结版本与独立参考](Core/README.md)列出 32 帧 C/E、位置复查、Class B 和旧版对比。
3. [原生验证与计时](Final/README.md)记录新位置、独立构建、编解码及控制测试。

[研究报告](../../atg_e103/README.md)。正式全帧未测。
""")
    title='## 2026-12-18 · E10.3　信息约简与低依赖概率引擎\n\n'
    marker='## 2026-12-18 · E10.2　可变计算预算与低依赖统一概率引擎'
    patch('README.md','## E10.2　硬件友好的统一概率引擎','## E10.3　基础信息与低依赖 CABAC\n\n[研究与交付](atg_e103/README.md) · [逐点与复算](results/'+token+'/README.md)')
    patch('results/README.md','## E10.2　统一概率引擎','## E10.3　基础信息与低依赖 CABAC\n\n[实验查询]('+token+'/README.md)')
    ledger=title+'原始重训练 Current，LB_HIGH，NumSignPred=4，QP22、27、32、37，步长 1。Y/U/V 分量先积分再按 6∶1∶1 加权。无补点，未开展正式全帧。\n\n'
    ledger+='### C/E 32 帧固定路径整数重放及原生解码\n\nC 四片、E 三片、CE 七片等权。下列各版 28 点完整。[全部候选与逐点数据](results/'+token+'/Core/README.md) · [开发与消融](results/'+token+'/Trails/README.md)。\n\n'+matrix(main)
    ledger+='\n### 两片新位置原生编解码\n\nRaceHorsesC 104 与 FourPeople 400 各三帧。每版 8 点完整。[码率与曲线](results/'+token+'/Final/README.md)。\n\n'+matrix(nat)
    ledger+='\n### Class B 旧位置重放与原生解码\n\n'
    for scope,description in [('B3','BasketballDrive 192 和 Cactus 96，各三帧、共八点。'),('B8','RitualDance 256，八帧、四点。')]:
        ledger+=description+'\n\n'+matrix([x for x in eligible if x['scope']==scope])+'\n'
    patch('TS_Predictor_Results_Ledger.md',marker,ledger)
    summary=next(x['ratio']for x in rows(fin/'time.csv')if x['benchmark']=='matched'and x['group']=='overall'and x['version']=='C1')
    patch('TS_Predictor_Experiment_Log.md',marker,title+f'C1 使地址与有效行及紧邻真值解耦。主组 −1.20921%，新位置原生 −0.89055%，同核耗时 {float(summary):.3f}%。D 系列考察可见预算和单乘积映射，E 系列限制邻接边遍历。\n\n[推导](atg_e103/02_engine.md) · [收益与失败记录](atg_e103/03_results.md) · [计时](atg_e103/05_timing.md) · [交付与边界](atg_e103/06_delivery.md)')
    sync()
if __name__=='__main__':index()
