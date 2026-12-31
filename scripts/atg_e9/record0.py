from foundation import *
from collections import Counter
from statistics import mean
import shutil,math
directory=D/'atg_e9_20261217/part0'
d=w/'docs/experiments/atg_e9'
directory.mkdir(parents=True,exist_ok=True);d.mkdir(parents=True,exist_ok=True)
def put(p,s):p.write_text(s.strip()+'\n')
def add(p,at,x):
    text=p.read_text()
    if 'atg_e9_20261217/part0' in text:return
    assert text.count(at)==1,(p,at)
    put(p,text.replace(at,x.strip()+'\n\n'+at))
def cp(p,name=None):shutil.copyfile(p,directory/(name or p.name))
for f in ['catalog','replay','cross','bypass']:cp(result/(f+'.csv'))
for f in ['points','bits','means','curves','qp']:cp(r/'second'/(f+'.csv'))
cp(r/'sign/summary.csv','signs.csv');cp(r/'spatial.csv','pixels.csv')
a=rows(directory/'points.csv')
for sc in ('main','classB','history'):
    pts={(x['title'],x['name'],int(x['qp'])):x for x in a if x['scope']==sc}
    assert len(pts)==32
    for f in ('curves','qp'):
        for x in rows(directory/(f+'.csv')):
            if x['scope']!=sc:continue
            v=curve(pts,x['title'],x['reference'],x['method'],int(x['replaced'])if f=='qp'else None)
            assert v['gap']<1.e-8 and all(abs(float(x[z])-v[z])<1.e-8 for z in BD)
modes={'ft2':'pilot','ftC':'capacity'}
assert len(rows(directory/'catalog.csv'))==68 and len(rows(directory/'cross.csv'))==16
assert len(rows(directory/'signs.csv'))==37*3
reference=json.loads((D/'retrained_cabac_anchor_20261211.json').read_text())
c=dict(scope='E9.0',source='a6955cfff80e75c1a434721dbfd0cd0cf4ecda76',current=reference['codec_commit'],binaries=reference['build']['binaries']['reference'],M=sha(r/'CP3-SHA256SUMS'),model={k:sha(r/(v+'.bin'))for k,v in modes.items()},implementation={f.name:sha(f)for f in t.glob('*')if f.is_file()and f.suffix in ('.cpp','.py','.hpp')},sign_probe=sha(r/'sign_probe/DecoderProbe'),sources={'fit':13,'transfer':8,'stability':8,'main':8,'classB':8,'history':8},compiled=['basis','context','forest'],packages={'lightgbm':'4.6.0','scipy':'1.15.3','numpy':'2.2.6'})
put(directory/'identity.json',json.dumps(c,indent=2))
put(directory/'README.md',"""# E9.0　数据登记

[研究记录](../../../atg_e9/01_probe.md) · [身份与摘要](identity.json) · [轨迹清单](catalog.csv) · [Current 和 M 交叉解码](cross.csv) · [基线算术写出](replay.csv)

[逐序列逐 QP](points.csv) · [片名四点](curves.csv) · [范围均值](means.csv) · [单点替换](qp.csv) · [含开发样本的位数](bits.csv)。单位为 kbps、dB 和百分比。每个 QP 仅将该点替换为候选，其余三点均来自该列参考。每行原始 Current 位数与对应质量保留，未补点。按分量积分后 6:1:1 加权，范围内各片名等权。

main 和 classB 为各自两个片名的三帧主测，history 为 C/E 两片名的 32 帧组。stability 的 BQMall 不同 QP 来自不同位置，只登记单点位数。ft2 和 ftC 为离线诊断编号，均使用原始 Current 决策和质量，包含同长的实验标记，未在新解码器核验。没有本轮原生四点、正式全帧或正式复杂度数据。fit 和 transfer 作为拟合输入，不进入均值。catalog 内的 log 留空表示该条的编码日志未随轨迹使用。

[旁路名义价格](bypass.csv)、[重建时符号置信度](signs.csv) 和 [局部输出校正](pixels.csv) 为互相独立的筛查。site 来自观察器的调用位置。signs 的 saved 单位为名义比特。pixels 的数值是逐帧 PSNR 改变量，未扣发送参数成本，未写出为编码流。
""")
put(d/'README.md',"""# E9　统一信息表示与实际编码效率

2026-12-17 启动。阶段目标为相对重训练 Current 的 B/C/E 综合 6:1:1 BD-rate 不高于 −1.5%，挑战 −2%。−1.2% 为研发节点。速度以同轮同条件的原始 Current 为 100%，关注平均 105% 和 103% 两档以及低 QP 重负荷点。E85-M 是增量对照。

主评价采用 LB_HIGH、NumSignPred=4、QP22/27/32/37、步长 1。正式全帧需另获用户授权。若获批准，固定从帧零开始，B 为 MarketPlace、RitualDance、Cactus、BasketballDrive、BQTerrace，C 为 BasketballDrill、BQMall、PartyScene、RaceHorsesC，E 为 FourPeople、Johnny、KristenAndSara。按完整序列各自 Y/U/V 公共质量区间的 PCHIP 对数码率积分计算三项 BD-rate，按 (6Y+U+V)/8 加权，最后十二片名等权。每个参考各自直接积分。项目另有站点默认抽样口径，禁止与全帧混合。缺失点不补，不把不同位置拼成单条曲线。额外配置独立登记。按 HHI 汇总口径排除画面哈希 SEI，另记文件总长，计入算法信令、载荷、转义和结束。编解码共同优化须对双方同时启用或均关闭。

[第一轮诊断](01_probe.md) · [原始比较明细](../results/atg_e9_20261217/part0/README.md)

当前仅有阶段证据，未完成正式目标。所有新增源码与运行文件位于 E9 隔离工作树，在程序身份冻结前不作为正式测试版本。
""")
put(d/'01_probe.md',"""# E9.0　可见信息、发生时刻和代价

2026-12-17。以原始重训练 Current 与 E85-M 为双基准。CP3 的 1,364 项编译输入已逐文件复核，重训练上下文表完全一致。旧 C/E 和 B 三帧主测共 16 点分别由原始重训练解码器读 Current、由 CP3 读 M，逐帧 MD5 对应相同。68 个可用输入窗口共 888 帧，存在重叠及拟合数据，不能视作 888 个独立样本。对所有输入逐事件复核 Current 区间和算术载荷，再用独立写出器运行 M。旧档中 24 个三帧四点输入和 BQTerrace 单点的 M 全文件一致。

## 方法和验证边界

采用 MATH-R16 对局部读者可见记录的约束。对原位预测，条件必须是双方解到当前位置时可实现的同一函数。重建时才计算出的量归入延后读出的单独假设，需对推迟、存储和区间变化另行计价。拟合记录中的语法调用点、帧内事件计数及重建后的邻域值仍需逐项核对编码器的同步路径。观察器能记录某量不足以证明它可直接部署。

令原始二元位为 $y$，E85-M 请求行为 $m$，名义概率 $p=(m+1/2)/512$。每个组独立学习条件修正 $f$，将对数几率调整为 $\\log(p/(1-p))+f$。用真实位的二元交叉熵训练，原 M 状态仍按原顺序演化。叶值先按 1/8192 量化，累计结果取最近的 1/128 单位，截到正负 4。最终请求行由修正后概率乘 512 向下取整得到。每个版本沿各自宽度、进位、终止与转义执行，加入与 M 同长的 SPS 测试槽。模型预共享，暂不讨论在线传模型。没有对解码可获得性、模型访存和实现开销给出无条件承诺。

两种诊断模型分别使用最多 40 棵 28 叶树、144 棵 46 叶树，合计文件分别为 344,264 和 848,840 字节。235 个特征包括既有状态、历史结果、路径计数、系数扫描进度、同一变换内的已解信息和邻域。拟合为旧 13 个八帧窗口及 8 个同片异位的 32 帧窗口。开发与评价窗口均未参与这次参数拟合，但部分用于早期版本与本轮选择。全新片名仍另行保留。

## 诊断结果

|范围|E85-M 对 Current|ft2 对 Current|ftC 对 Current|ftC 对 E85-M|
|---|---:|---:|---:|---:|
|C/E 三帧|−0.95048%|−1.23912%|−1.37412%|−0.42787%|
|B 三帧|−0.83548%|−1.08570%|−1.20444%|−0.37207%|
|C/E 32 帧|−0.95703%|−1.27189%|−1.39297%|−0.44064%|

三帧 C/E 取 RaceHorsesC 224、FourPeople 512。B 取 BasketballDrive 192、Cactus 96。32 帧取 RaceHorsesC 32、FourPeople 96。每片四点。32 帧中两片的 ftC 结果分别为 −0.94380% 和 −1.84214%。内容差异大。试验标记仅用于离线长度计量，ft2 和 ftC 尚未做原生编解码，不能将任何一项视为总体目标已达成。

## 其它方向

按调用位置、已知位序、Rice 参数和先前旁路前缀拟合，主测 C/E 名义节省约 0.029%，B 回退约 0.008%。仅 17 档的符号置信度分表也未稳定泛化。另在真实重建阶段采集边界代价，检查 1,132,307 个预测符号的解析顺序、幅值类别与重建记录。拟合更细的条件模型后，C/E 主测相对 M 的名义节省约 0.068%，B 约 0.024%，尚未扣延后读出的费用。先保留诊断结论。空间滤波初查从原始 YUV 与重建样本复算 16 点质量，亮度线性修正收益小，色度结果仍需计入补充信息。后续重点是更有增量的解码可见信息、紧凑表示及编码决策协作。

[复算数据和证据等级](../results/atg_e9_20261217/part0/README.md)
""")
add(D.parent/'README.md','- [E85-ClassB-1　','- [E9　统一信息表示与视频编码（2026-12-17）](atg_e9/README.md) · [可见性与价格诊断](atg_e9/01_probe.md) · [固定路径数据](results/atg_e9_20261217/part0/README.md)')
marker='## 2026-12-16 · E85-ClassB-1'
add(D/'README.md',marker,'## 2026-12-17 · E9.0\n\n[模型身份及固定路径短窗明细](atg_e9_20261217/part0/README.md)。ft2、ftC 为离线写出，未做原生验证。')
add(D.parent/'TS_Predictor_Experiment_Log.md',marker,'## 2026-12-17 · E9.0\n\n[统一口径](atg_e9/README.md) · [机制与限制](atg_e9/01_probe.md) · [明细](results/atg_e9_20261217/part0/README.md)。已核对重训练 Current 与 CP3。20 个语法组的两种容量模型均有离线增量，完整树规模较大。仅旁路分表和重建时符号置信度的跨内容净潜力有限。尚未进行正式全帧测试。')
ln=['## 2026-12-17 · E9.0','', '[逐点与来源](results/atg_e9_20261217/part0/README.md)。LB_HIGH，QP22、27、32、37，各组两片名四点齐全，分别为 C/E 三帧、B 三帧和 C/E 32 帧。固定路径整数写出，未补点，ft2 与 ftC 未做原生解码。','','|范围|参考|版本|Y|U|V|6:1:1|','|---|---|---|---:|---:|---:|---:|']
for v in rows(directory/'means.csv'):
    ln.append('|'+v['scope']+'|'+v['reference']+'|'+v['method']+'|'+'|'.join(f"{float(v[k]):+.5f}%".replace('-','−')for k in BD)+'|')
add(D.parent/'TS_Predictor_Results_Ledger.md',marker,'\n'.join(ln))
print('stage 0 data ready')

