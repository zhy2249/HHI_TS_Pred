from core103 import *
def tab(names,data):
    return '| '+' | '.join(names)+' |\n|'+('---|'*len(names))+'\n'+''.join('| '+' | '.join(map(str,l))+' |\n'for l in data)
def pct(z):return f'{float(z):.4f}%'.replace('-','−')
def val(z,n=2):return f'{float(z):.{n}f}'
def cases(labels,f):
    a=rows(top/(f+'_means.csv'))
    return [(t,r['category'],r['sequences'],*[pct(r[j]) for j in BD]) for t in labels for r in a if r['method']==t and r['reference']=='Current' and r['scope']=='CE32']
def scores():
    raw=rows(top/'primary_points.csv')
    prim=rows(top/'primary_curves.csv')
    ref=rows(top/'compare_means.csv')
    fmaps={x['version']:x for x in rows(top/'registry.csv')}
    def against(t,a='Current'):
        return next(x for x in ref if x['category']=='CE' and x['method']==t and x['reference']==a)
    def stage(t,m):return pct(next(x[BD[-1]]for x in rows(trial/t/'means.csv')if x['scope']=='CE32'and x['category']=='CE'and x['method']==m))
    text=r'''# 实验、反例与可迁移性

## 冻结边界

基准为原始重训练 Current `e25ebd60e3df`。从 E10.2 文档提交 `2d80ca6` 创建独立分支，起点源码树与基准相同。主技术对照为 E10.2 W1 的冻结可执行文件、模型和逐点码流。配置 LB_HIGH、NumSignPred=4、步长 1、QP 22、27、32、37。关闭码率控制，按 Current 决策、量化和重建，只修改最终熵编码。额外字段只来自本子流、当前语法与合法空间邻居。

| 分割 | 数量 | 用途及限制 |
|---|---:|---|
| fit、transfer | 21 点，360 帧 | 训练。回放所有事件，按族确定性蓄水池抽样 |
| main | 8 点，24 帧 | 旧开发窗，进入代价选择 |
| history、dev32、unseen32 | 28 点，896 帧 | 七片主组。历史标签原样保留，多轮筛选后已非盲测 |
| hold、extra | 12 点，152 帧 | 旧的其他时间位置，复查短窗与时长敏感性 |
| 新位置 | 两片各 4 点，各三帧 | 事先排除上述窗口和前两阶段的独立位置，冻结后原生编码 |
| Class B | 两片各三帧，一片八帧，各 4 点 | 旧数据，C/E 结果明确后才复查，无本轮拟合 |

每个原生版本对 48 个旧窗点做真实解码，共 1,072 帧次。包括 A1、B1 至 B4、C1 至 C2、D1 至 D4、E1 至 E2。逐帧核对流内 MD5 和整个解码重建的 SHA-256，与原始 Current 一致。每个主组点的原始流、配置、帧数和 PSNR 均可回溯。加载旧观测时按历史指纹验明，仅取节点的前 112 字节，训练输入排除旧参考图字段。

主组的码率来源是从实际路径重写完整 RBSP、逐位反解，再恢复防竞争和参数集。计费口径与原项目一致，去掉前后缀 SEI，保留其余 NAL 和实验标识，文件总位数另列。固定模型随程序预置，不按片下载。7 版主组每点的 SPS 扩展都实增 24 bit。若需要传模型，必须另计。每片 Y、U、V 单独在公共 PSNR 区间积分，使用项目台账的 PCHIP 和对数码率实现，最后按 $(6Y+U+V)/8$ 加权。C 四片，E 三片，总数取七片等权。

## 同窗 32 帧结果

'''+tab(['版','组','片数','Y','U','V','6∶1∶1'],cases(ship,'primary'))
    def field(t,n):return next(x for x in prim if x['scope']=='CE32'and x['title']==n and x['method']==t)
    text+='\n以下为逐片加权结果，起点以帧计。\n\n'+tab(['片名','起点',*ship],[(n,field('C1',n)['start'],*[pct(field(t,n)[BD[-1]])for t in ship])for n in TITLES])
    text+='\n下表各 QP 的列为七片单点相对码率变化均值。后三列为 28 点的计费位数合计，负号表示节省。首帧列含流头差额，低延迟段的后续帧另列。\n\n'
    detail=[]
    for t in ship:
        p=[x for x in raw if x['scope']=='CE32'and x['name']==t]
        z=[x for x in rows(top/'segments.csv')if x['name']==t and x['scope']=='CE32']
        assert len(p)==len(z)==28 and all(int(x['header_bits'])==24 for x in z)
        assert all(int(x['bits'])<int(x['current_bits'])for x in p)
        detail.append((t,*[pct(stat.mean(float(x['pct_cur'])for x in p if x['qp']==str(q)))for q in [22,27,32,37]],*[sum(int(x[f])for x in z)for f in ['first_delta','later_delta','overall_delta']]))
    text+=tab(['版','22','27','32','37','首帧','后续','总计'],detail)
    text+=r'''
每版的 28 个单点均减少计费比特，但各片幅度不同。逐点变化和各段原始位数都不能直接相加为 BD-rate。`Core/primary_qp.csv` 用四点曲线每次只替换一个 QP 估计积分敏感性，替换值同样不可直接求和。

## 相对历史版本直接积分

下表第一数值列为该行基准对 Current，其余列为各候选对该行基准。每一格从原始四点重新计算。E85-H 只有 RaceHorsesC 和 FourPeople 两条同窗曲线。A0-NT 为 E10 非时域联合模型，E10.1-E2 与 E10.3 E2 分属两个阶段。

'''
    historical=['E4.1','E85-H','E85-M','A0-NT','E10.1-E2','W1','U2','V3','V2']
    text+=tab(['基准','片数','对 Current','C1','D1','D2','D3'],[(b,against(b)['sequences'],pct(against(b)[BD[-1]]),*[pct(against(t,b)[BD[-1]])for t in ['C1','D1','D2','D3']])for b in historical])
    text+=r'''
C1 相对 W1 为 −0.0025%，D1 为 +0.0043%，没有充分证据表明压缩能力产生了普遍提升。C1 的主要优势在紧凑表示和地址对当前行、上一结果的显式解耦。D1 以不同分配实现近似压缩能力，仍有结果相关输入。旧 V2 的高容量收益没有计入本轮。

## 主要消融与无收益路径

'''
    matrix=[
    ('Width','h6q4','宽 6，每格 4 位'),('Width','h5q3','宽 5，每格 3 位'),('Width','h4q4','宽 4，每格 4 位'),
    ('Catalog','m1','排除辅助标签索引，保留原概率'),('Catalog','m3','初步排除整边观测'),('Catalog','m4','排除分族历史及两种几何算式'),
    ('Repeat','m7','优先复用比较与字段'),('Repeat','m8','进一步提高首次使用成本'),
    ('Renew','r0','训练与运行均含新增活动量'),('Renew','r2','运行时排除双组计数'),('Renew','r7','新增字段只用于拟合，A1'),
    ('Joint','none','A1 权值，关闭附加校准'),('Joint','raw','旧六组方向校准'),('Direction','score','另一冻结输入的得分方向'),('Direction','spread','同一输入改用两名义状态差'),('Joint','gain4','方向增益加大'),('Joint','quad','四次激活发布'),
    ('Flow','d12','基于访问和容量的中档分配'),('Flow','d18','提高访问预算'),('Flow','d26','高访问对照'),
    ('Precision','direct0','中档原始整数分割'),('Precision','direct1','中档半格舍入'),('Precision','wide1','较宽预算半格舍入'),
    ('Visible','v0','只在可见前缀拟合'),('Visible','v4','提高实测标签比重'),
    ('Strict','s0','排除当前行和有效极点寻址'),('Strict','s2','还去掉直接前位输入'),('Strict','s5','严格约束并增加有效容量，C1'),
    ('Turn','s1','跨度门，停用时不推进辅助历史'),('Turn','s2','同一门，继续推进辅助历史'),
    ('Chord','early0','C1 原曲线'),('Chord','early2','C1 三段曲线'),('Chord','light2','有限前缀三段曲线'),
    ('Selective','a302k15','单一预算解，D1'),('Selective','a302k11','同菜单低调用解，D2'),('Selective','a146k9','小容量解，D3'),
    ('Near','n1','去显式标签，保留整边'),('Near','n0','只取首个邻块，E1'),('Near','n5','首邻块，无分族历史，E2')]
    text+=tab(['系列','方案','条件','C/E'],[(p,m,msg,stage(p,m))for p,m,msg in matrix])
    text+=r'''
`Trails` 收录 14 个系列全部对照。首次复用成本测试 Catalog m7、m8 未将已选标记写回，两项都退化成 raw，结果仅作为故障记录。Repeat 在写回修复后重新拟合。强惩罚使族内不同判断由 1,231 降到 351，但代价明显。另有 305 号别名问题，早期含该字段的方案保留数值，不用于证明零直接反馈。Strict 将其显式剔除。跨度门和不推进历史可能分别损失信息，Turn 两行须成对解读。宽度、重复成本和字段限制涉及重训，结果是约束下的替代效果，不等于某个字段的条件互信息。

## 新时间位置的发码与迁移

选择当前拟合和方法选择均未使用的 RaceHorsesC 起点 104、FourPeople 起点 400，每片三帧。先用原重训练 Current 编码，再分别用冻结 C1 和 D1 编码并解码。共 24 个原生点。所有三帧流内 MD5 均正确，逐点编码重建、解码重建和 Current 重建哈希相同。W1 在相同输入上按冻结权值重写并原生解码，不能把这一列当成新跑的 W1 编码器。用同一份 Current 轨迹独立重写的 C1、D1 共 16 条码流与实测文件逐字节相同。

'''
    text+=tab(['实现','片名','Y','U','V','6∶1∶1'],[(x['method'],x['title'],*[pct(x[k])for k in BD])for x in rows(fin/'cross_curves.csv')if x['reference']=='Current'])
    text+='\n两片等权结果如下。直接对照列按 W1 的同位置四点另算。\n\n'
    text+=tab(['方法','对 Current','对 W1'],[(t,*[pct(next(x[BD[-1]]for x in rows(fin/'cross_means.csv')if x['category']=='CE' and x['reference']==b and x['method']==t))for b in ['Current','W1']])for t in ['C1','D1']])
    text+=r'''
这些结果只检验相同片名上的其他位置。首帧占比、场景及片名构成均发生变化。另一个 RaceHorsesC 起点 224、QP37 的三帧点，C1、D1、D3 均以默认开关实际编码并匹配既有重放。原生任务遇到 WSL 重启，使用检查点恢复，恢复失败的未完成点隔离后按相同源、起点和参数重跑。点级日志 CPU 时间不用于横向性能排名。

### Class B 单列

BasketballDrive 192、Cactus 96 各三帧。RitualDance 256 八帧。C/E 有稳定结果后冻结五个候选，重放及原生解码共 60 条流、280 帧次。没有用这三条片来选择权值或门限。这些位置在早期阶段已经观察过。

'''
    b=rows(top/'ClassB_curves.csv')
    text+=tab(['版本','BasketballDrive','Cactus','RitualDance'],[(v,*[pct(next(x[BD[-1]]for x in b if x['method']==v and x['title']==n))for n in ['BasketballDrive','Cactus','RitualDance']])for v in ship[:5]])
    text+='\n均有节省。三帧与八帧未混算，未纳入主窗口。当前没有跨配置或正式全帧结论。\n\n'
    text+=r'''## 影子码率与 RDO 的可识别边界

从 `Contexts.cpp` 读取 512 行、15 位小数的原始两符号价格。逐事件比较原行与新行的表价差，同时分别按真实整数区间计算选中分支的对数价格差。每帧重放输出与冻结的 RBSP 逐字节核对。使用完整主组，另从各帧开头分成互不重叠的 64 个常规事件组，末尾不满 64 位的部分只进入整段价格合计，不参加分组比例。

'''
    sh=rows(top/'shadow.csv')
    nums=[]
    for t in ['C1','D1']:
        a=[x for x in sh if x['method']==t];assert len(a)==896
        sm=lambda k:sum(float(x[k])for x in a)
        nums.append([t,round(sm('frac_raw')-sm('frac_new')),round(sm('integer_raw')-sm('integer_new')),int(sm('full64')),pct(sm('negative64')/sm('full64')*100),pct(sm('opposite64')/sm('full64')*100),val(sm('abs_error64')/sm('full64'),4)])
    text+=tab(['版','表价节省 bit','区间节省 bit','组数','表价回退','符号相反','平均绝对差 bit'],nums)
    text+=r'''
两个总量接近并不意味着局部变化相同。负表价组表示新模型对既定路径的局部预测较差。符号相反只统计两种差的乘积严格小于零。固定长度的连续片段不是编码器的备选模式，不能直接解释成候选排序翻转率。

设编码器用 $J_i=D_i+\lambda R_i$ 选出候选 $i$，新表价引起 $\delta_i$。要被候选 $j$ 翻转，必须有 $0\le J_j-J_i\le\lambda(\delta_i-\delta_j)$，严格翻转用严格上界。若所有竞争间隔都大于两侧误差界之和乘 $\lambda$，则当前最优不变。上述条件来自直接相减。当前数据只保留胜出路径，无法识别未胜出候选的 $\delta_j$、后续参考传播或联合 BD-rate。值得后续用影子价格记录决策间隔和前两名的实际状态回滚代价，本阶段没有动 RDO、RDOQ、量化或参考传播。
'''
    write(d/'03_results.md',text.rstrip()+'\n')
if __name__=='__main__':scores()
