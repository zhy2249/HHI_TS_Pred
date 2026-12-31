from results102 import *
def patch(file,old,block):
    p=D/file
    original=subprocess.check_output(['git','show','7eaa61f:docs/experiments/'+file],text=True,cwd=W)
    assert original.count(old)==1
    add='<!-- E102 begin -->\n'+block.rstrip()+'\n<!-- E102 end -->\n\n'
    now=p.read_text()
    check=re.sub('<!-- E102 begin -->.*?<!-- E102 end -->\n\n','',now,flags=re.S)
    assert check==original
    write(p,original.replace(old,add+old,1))
def index():
    rate=rows(top/'primary_means.csv');nat=rows(fin/'native_means.csv')
    eligible=rows(top/'ClassB_means.csv')
    def matrix(v):return tab(['方法','范围','片数','Y','U','V','6∶1∶1'],[(x['method'],x['category'],x['sequences'],*[pct(x[k])for k in BD])for x in v if x['reference']=='Current'])
    main=[x for x in rate if x['scope']=='CE32'and x['method']in ship]
    token='atg_e102_20261218'
    write(trial/'README.md',"""# E10.2 拟合分割与候选重放

[样本清单](cases.csv)记录原始 Current 片段、码率、定位及摘要。[基准身份](identity.json)与[目录校验](catalog.json)可单独核实。T0 只运行开发和主窗口。Carrier 是受特征别名影响的诊断对照，修订版为 Basis。条件差值不可相加。

各目录的 points 表为每点的实际重写码流和基准数值，curves 为各标题分量及加权曲线，means 为可用类别均值，qp 为只替换一个 QP 的积分，segments 为首帧与后续差额。主组 CE32 和旧 alt32、CE3、alt3 分开。

"""+'\n'.join('- '+m+'　'+' · '.join('['+k+']('+m+'/'+k+'.csv)'for k in ['means','curves','points','qp','segments'])for m in phases)+'\n')
    write(top/'README.md',"""# E10.2 逐点实验记录

[身份与模型](registry.csv) · [文件指纹](catalog.json) · [WPP 与 Tile](WPP_Tile.csv)

| 用途 | 逐点 | 曲线 | 平均 | QP 替换 |
|---|---|---|---|---|
"""+''.join(f'| {name} | [码率及 PSNR]({prefix}_points.csv) | [分量]({prefix}_curves.csv) | [汇总]({prefix}_means.csv) | [单点]({prefix}_qp.csv) |\n'for name,prefix in [('C/E 主窗及旧位置','primary'),('旧版直接比较','compare'),('B 类单列','ClassB')])+"""
- [语法分摊](families.csv)、[调用次数](traffic.csv)、[首帧及后续帧](segments.csv)、[实际模型和访问](rom/summary.csv)、[软件对象](rom/measure.csv)。
- [B 类原生解码](ClassB_decoded.csv)以及各版以编号命名的解码表用于核对 MD5 和重建 SHA-256。表中并发解码耗时只用于核验任务记录，性能使用 [Final](../Final/README.md) 中的同核交替实验。
- 运行宏开启时默认 profile=1，解码端通过 SPS 识别，关闭时为原始语法。候选计费包含信令，文件总比特列保留 SEI。每个主组方法七片四点，未测正式全帧。
""")
    write(fin/'README.md',"""# E10.2 独立位置和时间

- [预留时间位置](independent_scope.json)、[原生四点](native_points.csv)、[逐片分量](native_curves.csv)、[按组汇总](native_means.csv)、[单点替换](native_qp.csv)。两片三帧。原生长时作业使用进程检查点，计时另列。
- [重放逐字节核验](emissions.json)、[关闭宏](off_proof.json)、[解包重建](fromzip_ready.json)、[解包再编码](reencode.json)。
- [交替顺序和原始秒数](clock.csv)、[逐序列逐 QP 计时](per_point.csv)、[总计与波动](time.csv)。pilot、matched、stress、specialized 的行数、参考与对照各自独立。E101 在本表专指 E10.1 E2。
- [串行编码核验](serial.csv)、[编码时间](enc.csv)、[对象净增量](resource_abi.csv)、[构建条件](resource_compile.json)、[有限区间](maths_ranges.json)、[文件指纹](catalog.json)。
""")
    write(M/'README.md',"""# E10.2 短窗数据索引

原始重训练 Current，LB_HIGH，固定决策，QP 22、27、32、37。

1. [筛选与消融](Trails/README.md)保留开发范围和所有方案。
2. [冻结版本与独立参考](Core/README.md)列出 32 帧 C/E、位置复查、Class B 和旧版对比。
3. [原生验证与计时](Final/README.md)记录新位置、独立构建、编解码及控制测试。

[研究报告](../../atg_e102/README.md)。正式全帧未测。
""")
    patch('README.md','## E10.1　非时域统一熵编码','## E10.2　硬件友好的统一概率引擎\n\n[研究与交付](atg_e102/README.md) · [逐点与复算](results/'+token+'/README.md)')
    patch('results/README.md','## E10.1　非时域统一熵编码','## E10.2　统一概率引擎\n\n[实验查询]('+token+'/README.md)')
    label='## 2026-12-18 · E10.2　可变计算预算与低依赖统一概率引擎\n\n'
    ledger=label+'原始重训练 Current，LB_HIGH，NumSignPred=4，QP22、27、32、37，步长 1。每片分量先积分再按 6∶1∶1 加权。均无补点。正式全帧未测。\n\n'
    ledger+='### C/E 32 帧固定路径重写及原生解码\n\n每版 28 点全部完成。C 为四片，E 为三片，CE 七片等权。其余诊断与对照见[各阶段完整记录](results/'+token+'/Trails/README.md)。\n\n'+matrix(main)
    ledger+='\n### 新位置原生编解码\n\nRaceHorsesC 起点 80、FourPeople 起点 224，各三帧。每版 8 点，逐样本一致。\n\n'+matrix(nat)
    ledger+='\n### B 类旧窗重放及原生解码\n\n'
    for scope,description in [('B3','BasketballDrive 192 和 Cactus 96，各三帧、共八点。'),('B8','RitualDance 256，八帧、四点。')]:
        ledger+=description+'\n\n'+matrix([x for x in eligible if x['scope']==scope])+'\n'
    ledger+='[主窗及分量记录](results/'+token+'/Core/README.md) · [原生点及时间](results/'+token+'/Final/README.md)'
    patch('TS_Predictor_Results_Ledger.md','## 2026-12-18 · E10.1　未参与拟合的新位置原生四点',ledger)
    patch('TS_Predictor_Experiment_Log.md','## 2026-12-18 · E10.1　未参与拟合的新位置原生四点',label+'保留原概率快慢状态，统一整数行、四位共享格点和分族残差矩更新。W1 短前缀主组 −1.20677%，独立新位置两片 −0.90321%。U1 将索引与当前概率行解耦。V2 放宽容量后主组 −1.43251%。\n\n[推导](atg_e102/01_theory.md) · [主结果和失败记录](atg_e102/03_results.md) · [同核计时](atg_e102/05_timing.md) · [交付范围](atg_e102/06_delivery.md)')
    sync()
if __name__=='__main__':index()
