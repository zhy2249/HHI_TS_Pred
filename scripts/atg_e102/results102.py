from core102 import *
def tab(names,data):
    return '| '+' | '.join(names)+' |\n|'+('---|'*len(names))+'\n'+''.join('| '+' | '.join(map(str,l))+' |\n'for l in data)
def pct(z):return f'{float(z):.4f}%'.replace('-','−')
def val(z,n=2):return f'{float(z):.{n}f}'
def cases(labels,f):
    a=rows(top/(f+'_means.csv'))
    return [(t,r['category'],r['sequences'],*[pct(r[j]) for j in BD]) for t in labels for r in a if r['method']==t and r['reference']=='Current' and r['scope']=='CE32']
def scores():
    subset=rows(top/'primary_points.csv');allmeans=rows(top/'primary_means.csv')
    direct=rows(top/'compare_means.csv');titles=rows(top/'primary_curves.csv')
    f=rows(top/'families.csv')
    text=r'''# 收益、消融和独立核验

## 口径与证据层次

以重训练 Current `e25ebd60e3df` 为基准，源树 `6d0082bf83a8`。本轮从 E10.1 仅含文档的提交 `7eaa61f` 建立隔离分支，起点源码树与基准相同。沿用 LB_HIGH，NumSignPred=4，帧步长 1，固定 QP 22、27、32、37。RDO 和量化仍用原概率估计，只改最终算术写出。固定决策模式在编码器中拒绝码率控制。

每条曲线分 Y、U、V，按公共 PSNR 范围、PCHIP 插值和对数码率积分。对每片先算 $(6Y+U+V)/8$，再对七片等权。使用项目 `ts_results_ledger.py` 的同一计算实现，验证交叉计算差小于 $10^{-8}$ 个百分点。固定决策使两端四点 PSNR 一一相同。下列主表的码率取实际整数重写、含 SPS 和防竞争字节的计费位数。与基准统一剔除前后缀 SEI，完整文件位数仍在 points 表中。16 位模型标识在主窗口每点实际增加 24 bit。模型权值作为两端内置常量计入存储，若需按内容下载将改变本结论。

| 样本 | 用途 | 能支持的结论 |
|---|---|---|
| 21 个拟合点，共 360 帧 | 估计门限、权值、成本和预算 | 仅供拟合与诊断 |
| 8 个 main 点，共 24 帧 | 原开发集，Robust 路径也用于选型 | 开发判断 |
| 28 个 32 帧点，共 896 帧 | C/E 主窗口，包含 history、dev32、unseen32 | 多轮选型后的固定路径表现 |
| 12 个旧附加点，共 152 帧 | 两个三帧窗和一个 32 帧窗 | 位置敏感性 |
| 2 片各 4 点，各 3 帧 | 本轮预留位置原生编码与解码 | 相同片名的新位置检查 |
| Class B 12 个旧短窗点 | 预先冻结五版后单列 | 跨尺寸迁移风险 |

训练窗口与本轮独立位置逐一检查不重合。历史已观察过的样本沿用原标签，`unseen32` 不代表在这轮仍盲测。每个研究版本首先反解重放产生的常规位和旁路位，再用真实解码器检查每帧 SEI 及完整重建 SHA-256。主表没有把 28 个点全部重新跑一遍编码器。新位置、发码字节一致性及边界试验另列。没有正式全帧结果。

## 32 帧主窗口

'''+tab(['版本','类别','片数','Y','U','V','6∶1∶1'],cases(ship,'primary'))
    text+='\n'+tab(['片名','起始帧']+ship,[(name,next(x['start']for x in titles if x['scope']=='CE32'and x['title']==name),*[pct(next(x[BD[-1]]for x in titles if x['title']==name and x['method']==t and x['scope']=='CE32'))for t in ship])for name in TITLES])
    text+=r'''
各片各 QP 的实测位数与 PSNR 见 `Core/primary_points.csv`，逐片分量见 `primary_curves.csv`。`primary_qp.csv` 将四点中仅一个 QP 替换成候选，用于积分敏感性检查，四个替换值不能相加。下表的 QP 列采用七片逐点码率变化的等权均值，汇总列按 28 点直接合计原始位数，二者均不等于 BD-rate。首帧列含该窗头部变化。

'''
    detail=[]
    for v in ship:
        p=[x for x in subset if x['scope']=='CE32'and x['name']==v]
        z=[t for t in rows(top/'segments.csv')if t['name']==v and t['scope']=='CE32']
        assert len(z)==len(p)==28 and all(int(x['header_bits'])==24 for x in z)
        assert all(int(x['bits'])<int(x['current_bits'])for x in p)
        detail.append([v,*[pct(stat.mean(float(x['pct_cur'])for x in p if x['qp']==q))for q in ('22','27','32','37')],*[sum(int(x[k])for x in z)for k in ['first_delta','later_delta','overall_delta']]])
    text+=tab(['版本','22','27','32','37','首帧 Δbit','后续 Δbit','合计 Δbit'],detail)
    text+=r'''
所有交付版本的 28 个同质量点都减少了计费比特。W1 在低 QP 少算一部分，牺牲主要集中在 22 和 27；片内后续帧仍贡献了大部分总节省。较高码率的 C 类对原始位数占比影响更大。七片等权的结论不能直接外推为总文件体积下降相同比例。

## 同窗重算旧版参考

每一列都从原始四点重算。第一列为该参考相对 Current；其余列为本轮版本相对表中参考。正值表示本轮版本需要更多码率。E85-H 仅有 RaceHorsesC 与 FourPeople 两片的同窗资料。U3-syntax 仍使用参考结构标签，U3p-deep 还有额外时域信息。
 
'''
    peers=['E4.1','E85-H','E85-M','A0-NT','U3-syntax','U3p-deep','D1','E2','E1','G1']
    def ref(t,b):return next(x for x in direct if x['method']==t and x['reference']==b and x['category']=='CE')
    text+=tab(['参考','片数','对 Current','W1','U1','V3','V2'],[(b,ref(b,'Current')['sequences'],pct(ref(b,'Current')[BD[-1]]),*[pct(ref(t,b)[BD[-1]])for t in ['W1','U1','V3','V2']])for b in peers])
    text+='\nE10.1 的 G1 保持较高的短窗收益。本轮没有把 G1 的结果算为自己的突破。V2 的价值主要在高容量上界参照和去掉大概率映射表，W1 侧重同一权值库的计算裁剪。U1 对取消显式真值反馈更有意义。\n\n'
    text+='## 按控制条件解释消融\n\n'
    matrix=[('T0','e2','重建 E2 原行与原输出'),('T0','static','固定 E2 地址，去校准'),('T0','silenced_adapt','原模型抹去历史真值，保留校准'),('T0','uniform_alone','仅简单混合'),('Phase','lean','无辅助真值，六组校准'),('Phase','tri','同权值，仅三组校准'),('Arc','ref','并行曲率，六组校准'),('Arc','fixed','同权值，不开校准'),('Basis','raw','保留当前行参与寻址'),('Basis','parallel','不读当前行寻址'),('Basis','linked','允许显式历史真值'),('Gate','linked7','关闭显著性与长跨度幅值预测'),('Epoch','main','收短时钟，六组校准'),('Epoch','blocks','收短时钟，关闭校准'),('Epoch','turn','收短时钟，全部校准'),('Useful','wide','固定 286 包预算'),('Scale','slow','同权值，按 QP 标记取前缀'),('Scale','low','继续缩短并跳过高负载段'),('Useful','full','每族 32 包')]
    def get(p,m):
        v=next(x for x in rows(trial/p/'means.csv')if x['category']=='CE'and x['scope']=='CE32'and x['method']==m)
        return pct(v[BD[-1]])
    text+=tab(['阶段','方法','受控条件','七片'],[(p,m,why,get(p,m))for p,m,why in matrix])
    text+=r'''
消融刻画给定训练和约束下的取舍。T0 抹位破坏了训练分布，只能用于诊断，不能视为该信息独立使用时的价值。Basis 对候选重训，混合了信息和有限拟合差异。Epoch 的三条路径直接共用权值，能比较发布机制。V3 与 W1 共用所有格点，W1 改前缀、相位和后续校准，二者直接 BD-rate 为 '''+pct(ref('W1','V3')[BD[-1]])+r'''。按整个后缀重算后，这项差异才是实际预算损失。

第一轮 L1 在切入首个划分节点之前读取了不同的 QP 标签，未通过逐样本检查。两端改为保留与观测段一致的就绪位，L2 及之后全部复核，L1 不进入正式表。Carrier 的第 18 族仍可通过派生特征 204、207 读到有效极点。Basis 重新限制并训练该族，其余 19 族沿用相同权值。Carrier 保留为问题记录，不用其证明地址独立性。

`Trails` 保留 T0、Trial、Phase、Arc、Plan、Carrier、Basis、Gate、Epoch、Useful、Burst、Robust、Scale 的全体候选点、分量积分、单点替换和首帧拆分。Gate 对 24 种控制条件全部重放。Burst 把每次启动的代理费用从 4 提到 5，加入跨度或 QP 激活；Robust 用原开发点与拟合点重新估价。两者最优短窗均未超过同存储下的 V3，且过多条件可能增加分支，故只保留诊断资料。没有把训练代价下降当作实测提升。

## 语法热点和实际区间价格

下表按 W1 在七片上的访问量列出高频族及高价值族。价格取各自真实区间上的 $\log_2(R/u)$ 之差，单位为 bit。族编号对应 `E102/Family.h` 的硬编码映射。表中未单独量化终止和头开销，价格的分摊依赖顺序，不能直接认作移除该族的独立收益。

'''
    text+=tab(['族','正则事件','行改变','表读取','区间节省','每千次节省'],[(x['group'],x['events'],x['changed'],x['packets'],val(x['price'],1),val(1000*float(x['price'])/int(x['events']),2))for x in f if x['version']=='W1'and int(x['group'])in (0,1,2,6,7,10,11,12,13,16)])
    text+=r'''
第 12 族是显著性相关高频通路，访问量约 829 万，价格节省小；第 10 族涉及末位置，访问量约 284 万，节省约 3.91 万 bit。由此支持对显著性采用严格预算。第 11 族在此路径的区间价格略为负数，适合后续复核，不能直接断言删除后一定提高 BD-rate。

## 新位置的原生短窗

RaceHorsesC 起点 80、FourPeople 起点 224，各 3 帧。先冻结 P2，另以 C/E 旧窗的压缩和计算预算选定 W1，两个方法用相同新位置和原始 Current 直接编码。P2 结果没有进入 W1 拟合或选型。复用相同片名，因此只验证时间位置迁移。每点检查输入片段摘要、配置、编码重建、解码重建、三帧 SEI 和与基准相同的 PSNR。检查点恢复保护了长时编码任务，编码器日志 CPU 不作正式横向计时。

'''
    text+=tab(['方法','片名','Y','U','V','6∶1∶1'],[(v,x['title'],*[pct(x[j])for j in BD]) for v in ['P2','W1']for x in rows(R/'independent'/(v+'_curves.csv'))])
    text+=r'''
P2 与 W1 两片等权分别为 −0.9589% 和 −0.9032%。首帧比例、内容位置和片名构成一起改变，不能据此估计单独的首帧偏差。另取 RaceHorsesC 起点 224、QP37、三帧，W1、U1、V2 的默认原生编码与各自重放逐字节一致，并通过原生重建核对。单点吻合不能证明整套数据已做原生编码。

## 单列 Class B 迁移

使用 BasketballDrive 起点 192 和 Cactus 起点 96 各三帧，RitualDance 起点 256 八帧。五个版本冻结之后读取既有轨迹，每片四点。共 60 个重写码流和 280 帧次真实解码。它们不是本轮拟合或预算选择数据，过去阶段已经观察过这些内容。

'''
    cls=rows(top/'ClassB_curves.csv')
    text+=tab(['版本','BasketballDrive','Cactus','RitualDance'],[(t,*[pct(next(x[BD[-1]]for x in cls if x['title']==n and x['method']==t))for n in ['BasketballDrive','Cactus','RitualDance']])for t in ['W1','U1','U2','V3','V2']])
    text+='\n三条短窗都有节省，整体弱于 C/E 主窗口。帧长不同，未将三帧、八帧和 C/E 32 帧混算。尚无跨配置收益证据。\n'
    write(d/'03_results.md','\n'.join(a.rstrip()for a in text.splitlines())+'\n')
if __name__=='__main__':scores()
