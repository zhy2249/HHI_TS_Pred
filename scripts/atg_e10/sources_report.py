from book import *
def go():
    self_test()
    part='A0';a=combine('A0',part);hist=combine('history',part)
    pricing('A0',part)
    files(part,R,'',['cases.csv','identity.json','fit/coverage.csv'])
    files(part,R/'A0','',['fixed.json','weights.json','sizes.csv','clock_base/clock.csv','clock_base/means.csv','native/full/lowdelay_RaceHorsesC_s224_f3_q37/verified.json'])
    files(part,R/'versions/A0','program_',['identity.json'])
    costs=rows(R/'A0/clock_base/means.csv');tim={x['method']:float(x['rel'])for x in costs}
    assert len(rows(R/'A0/clock_base/clock.csv'))==112
    assert len(rows(R/'A0/decoded.csv'))==589
    book=hist['means']+a['means']
    vv={(v['method'],v['category']):v for v in book if v['scope']=='CE32'}
    labels=['校准','只校准帧间','只校准系数','常规历史','语法路径','空间几何','邻块频域','参考亮度','参考结构','运动及配准差异','自适应状态','系数进度','空间与频域','路径与历史','时域联合','无时域联合','全部联合','联合去自适应列']
    names=[s.split()[0]for s in (R/'A0/order.txt').read_text().splitlines()]
    meta=['|编号|输入|范围|C|E|七片|获益片数|解码时间比|','|---|---|---|---:|---:|---:|---:|---:|']
    for i,(m,label) in enumerate(zip(['E4.1']+names,['原版四级表']+labels)):
        def v(k):return pct(vv[m,k]['bd_611_pct'])
        cpu='%.2f%%'%tim[m] if m in tim else '未计'
        meta.append(f"|{i if i else '旧'}|{m}|{label}|{v('C')}|{v('E')}|{v('CE')}|{vv[m,'CE']['wins']}/7|{cpu}|")
    comps=[]
    for joint,p,q,k in [('PH','P','H','base'),('SF','S','F','base'),('VRM','V','M','baseT'),('PHSFAKVRM','PHSFAK','VRM','base')]:
        if joint=='VRM':continue
        for cat in ['C','E','CE']:
            rows0=[]
            for z in a['curves']:
                if (cat=='CE'or cat==z['category'])and z['scope']=='CE32'and z['method']==joint:
                    title=z['title']
                    f=lambda m:next(float(t['bd_611_pct'])for t in a['curves']if t['scope']=='CE32'and t['title']==title and t['method']==m)
                    rows0.append(f(joint)+f(k)-f(p)-f(q))
            comps.append(dict(joint=joint,left=p,right=q,control=k,group=cat,diff_pp=stat.mean(rows0),min=min(rows0),max=max(rows0)))
    dump(M/part/'interaction.csv',comps)
    querydocs(part,'A0 的 18 个独立拟合与 E4.1 对照','E4.1 沿用冻结旧表，原生解码校验逐帧 MD5。A0 另比对完整 YUV 的 SHA-256。`cases.csv` 列原始素材的起点和基准码流，`fixed.json` 记录拟合列及约束，`weights.json` 与 `program_identity.json` 固定模型和构建身份。`interaction.csv` 采用报告中的同组四项对照。')
    header='E10 A0　分离各类预测信息'
    body=r'''# E10 A0　分离各类预测信息

2026-12-17。目标是找出统一模型最需要的信息。以真实语法为观测对象，分别拟合 18 个独立模型，另核验原 E4.1。各模型只能从重训练 Current 出发。联合模型用于看重叠和代价，不把整组称为统一技术。

## 一　共同参考和验证链

采用重训练 Current `e25ebd60e3df3680aa1dcb394b9f1078ea0d84da`。隔离开发起点 `266ce7b` 的 source 树与该基准一致，原始程序、上下文和配置的哈希见 [identity](../results/atg_e10_20261217/A0/identity.json)。LB_HIGH，NumSignPred=4，步长 1，QP22、27、32、37，单片、单 tile、WPP 关闭。固定已有模式、量化、重建和原概率更新，只改最终算术写出。实验 SPS 扩展占用索引 7，用 16 位标识；每条测试码流实际多 24 位，已计入。排除哈希 SEI，另报全文件长度。Y、U、V 各以 PCHIP 积分对数码率，在每片上取 $(6Y+U+V)/8$，最后片名等权。未做正式全帧。

- 拟合用 21 个 C/E 片段点，共 360 帧。1,046.5 万个常规事件按族作确定性蓄水池抽样，保留 5,790,328 行。当前真值只作标签，抽样不改变下一时刻的历史更新。
- CE32 四个 C 片起点按 BasketballDrill、BQMall、PartyScene、RaceHorsesC 顺序为 64、64、320、32。三个 E 片按 FourPeople、Johnny、KristenAndSara 顺序为 96、64、448。各 32 帧。其他窗口见 [逐点索引](../results/atg_e10_20261217/A0/README.md)。同一片名的拟合与评估时间不交叠。此前 E9 已经观察过旧窗口。原 E4.1 的训练来源也不同。
- 在观测器中保留几何、参考图和系数观测，实际算术解码沿用 Current。1,432 个基准子流全部逐字节复原。对所有试验用整数逆过程逐位核验，再封装实际码流，含终止、字节对齐和防竞争字节。主要窗口全部有原生解码。E4.1 的 48 个点核对 1,072 个帧哈希。A0 共 589 个配置与码流组合、17,427 帧次原生解码，逐帧 MD5 和重建文件 SHA-256 全部一致，含回退。未获原生解码的附加组已逐点标注。
- 原生复编码抽查为 A0 的 17 档，RaceHorsesC 224 起连续 3 帧，QP37。76,888 计费位，文件 9,785 字节，码流逐字节等于重放，编码和解码 YUV 等于 Current。编码进程 CPU 136.443 秒，单点未配对计时。大表中的 32 帧结果属于原码流固定决策重放加原生解码，不能称为全部逐片原生重编码。

## 二　独立技术对照

@TABLE@

解码时间为同核 4、RaceHorsesC 32 和 FourPeople 96 各 QP22/37 的 32 帧，正反两轮，进程用户加系统 CPU 秒之和相除。原始重训练 Current 共 16.319 秒，A0 回退 16.258 秒，完整联合 29.019 秒。全组核对原生逐帧哈希，不写 YUV。实现含通用特征展开和条件树遍历。时间代表本次原型，不能用来断言某种信息的最低计算成本。未计的对照仍提供存储和访问统计。详见 [同核原始时间](../results/atg_e10_20261217/A0/clock_base_clock.csv) 与 [按语法计数](../results/atg_e10_20261217/A0/A0_families.csv)。

## 三　哪些量是独立的

以当前上下文 $c$、原概率行 $r$ 和帧间标记为共同观测。分为 20 族，目标是给 Current 的初始对数几率 $\log((r+0.5)/(511.5-r))$ 拟合一次条件变化。每族至多 32 棵 16 叶树，层深上限 6。各行从原始概率重新训练，单独量化叶值。共同的几率行变换没有读取旧版历史预测量。每个控制项有同样的参与事件集合。实际列清单见 [冻结定义](../results/atg_e10_20261217/A0/fixed.json)。

- H 使用近四个上下文与位值、最近原始行、相对变化和历史长度。P 读当前路径标记、块模式、分量和已确定的掩码。它们共享历史决策的结果。
- S 包括尺寸、可分割性、左右或上方接触统计及跳过覆盖。F 包括邻块已编码的末位置频带、填充、非零覆盖。S 与 F 都可由相邻块结构决定，各自可运行，语义并不正交。
- V 在帧间使用参考图局部亮度及相对尺度，R 使用已完成参考图的结构标签，M 使用运动场和配准后的亮度差。M 要读取像素，不能当作纯运动矢量收益。VRM 一次联合拟合。T3 以帧间模型 baseT 校准。V 在 28 个首帧上合计多 672 位，恰好是标识开销；后续合计节省 179,680 位。
- A 读取概率模型双时间尺度状态、速率、权重以及过去创新 $1024y-2r-1$ 的全局和族内滤波值。K 只在系数相关族读显著性、末位置、幅值进度、局部邻域和符号预测进度。K 对照为 baseK。旁路位在本次共同条件下未改动。早期专门用于某流水线输出误差的校准依赖上游行，本轮改为对 Current 原行求误差。不能把新估值解释为原级联模块逐个开关的损益。

## 四　交互诊断及设计取舍

设 $b(X)$ 为同一片名、位置、QP 及基准下的 BD-rate 百分数。用 $b(XY)+b(0)-b(X)-b(Y)$ 描述相对控制项的重叠，正数为联合节省低于两个独立改善相加的量。该差包括容量、样本、非线性积分和统计依赖，不等同于互信息。七片平均 PH 为 +0.08907 个百分点，SF 为 +0.22611 个百分点。无时域组和 VRM 的公共事件支持不同，作为以 base 为共同校准的工程对比，见 [交互明细](../results/atg_e10_20261217/A0/interaction.csv)。完整联合和不含 A 的独立重拟合仅差约 0.0094 个百分点，不能推断自适应信息无用。A 在独立拟合时仍有 0.2129% 节省。

完整联合的 28 个首帧共节省 52,024 位，其余帧节省 333,584 位。分语法概率价格显示时域在划分、跳过等事件最有价值，系数显著性的大量事件分摊到的收益低。由此优先研究带资源约束的统一预测状态，相同状态应能吸收不同来源的证据，允许后来的证据限制早先证据的影响。要在相同可用输入和表预算下检验该限制的价值。

## 五　脚本需求交接单

1. 轮次与源码　test_ATG_E10_A0，codex/atg-e10，隔离快照 versions/A0/HHI，清单 9beb1e5b。
2. 方法与顺序　重训练 Current、原 E4.1、A0 的 1 至 18 档，编号同表。JVET_BJUT_ATG_E10 默认 17，HHI_ATG_E10=0 回退。
3. 对照与通道　原始参考程序，身份按 identity.json，无新服务器通道。
4. 测试矩阵　LB_HIGH 七片 32 帧四点，另有异位对照。仅归档。
5. 程序与产物　编码、解码和分析器均已构建，日志核对 revision=A0 及对应 profile。
6. 写表与回传　逐点、分量、时间及一致性资料见 A0 目录。
7. 本轮验收　本地短窗完成，不发起正式全帧测试，无需另行提交。'''
    body=body.replace('@TABLE@','\n'.join(meta)).replace('上方接触','上方接触').replace('左右或上方','左侧或上方').replace('；','，')
    for old,v in zip(['+0.08907','+0.22611'],[comps[2],comps[5]]):body=body.replace(old,f"{v['diff_pp']:+.5f}")
    write(d/'01_sources.md',body+'\n')
    record(part,header,'01_sources.md',book,['固定决策重放，CE32 主表全经原生解码，无补点。','重训练 Current 共同起点。分开训练独立来源和联合对照，复原 1,432 个原始子流，A0 的 589 次解码和一个原生编码点通过。'])
if __name__=='__main__':go()
