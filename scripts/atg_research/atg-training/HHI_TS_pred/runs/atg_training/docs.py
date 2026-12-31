from finaldata import *
import statistics as st
docroot=W/'docs/experiments'
doc=docroot/'cabac_model_training'
data=docroot/'results/cabac_model_training'
doc.mkdir(exist_ok=True);data.mkdir(exist_ok=True)
def rd(path):return list(csv.DictReader(P(path).read_text().splitlines()))
def write(p,x):synced(p,x.strip()+'\n')
def intro(p,tag,s):
 txt=p.read_text()
 if 'cabac_model_training/'not in txt:
    assert txt.count(tag)==1
    write(p,txt.replace(tag,s+'\n\n'+tag))
def table(cols,body):
 return '\n'.join(['| '+' | '.join(cols)+' |','| '+' | '.join(['---']*len(cols))+' |']+['| '+' | '.join(map(str,q))+' |'for q in body])
def main():
 for name in ['changes','raw','timing','rates','instructions','candidates','rejection','native']:
    syn=R/(name+'.csv');synced(data/syn.name,syn.read_bytes())
 a=json.loads((R/'artifact.json').read_text())
 for k,v in a.items():assert sha(W.parent/k)==v['hash']
 docs=H/'source/App/CabacModelTraining/README.md'
 synced(doc/'usage.md',docs.read_bytes())
 weights=H/'source/Lib/CommonLib/E10ModelWeights.inl'
 assert sha(weights)==sha(R/'plain.inl')
 assert (R/'clean/HHI'/weights.relative_to(H)).read_bytes()==weights.read_bytes()
 assert sha(B/'e10-mixed/source.zip')=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 vals=rd('raw.csv')
 assert len(vals)==18 and all(r['tuned_rows']==r['recompiled_rows'] for r in vals)
 sums=[];out=[]
 for g in ('1','2','3'):
    for split in ['train','valid','test']:
        y=[r for r in vals if r['group']==g and r['split']==split]
        total=lambda k:sum(int(v[k])for v in y)
        a0,b0=total('seed'),total('tuned')
        sums.append([g,split,total('frames'),total('bins'),total('active'),total('feedback'),a0,b0,'%+.4f%%'%(100*(b0/a0-1))])
        assert (b0<a0)==(split=='train')
    for cfg in ['LB','RA']:
        v=[r for r in rd('native.csv')if r['configuration']==cfg and r['group']==g]
        assert len(v)==2 and v[0]['rec']==v[1]['rec']
        pre,post=[int(z['bytes'])for z in v]
        diff=next(int(x['tuned'])-int(x['seed'])for x in vals if x['group']==g and x['label']==cfg+'_crop')
        stamp=8 if cfg=='LB'else 16
        assert post-pre==diff+stamp
        out.append([g,cfg,pre,post,diff,stamp,post-pre])
 t=rd('timing.csv');assert len(t)==128 and len(set(r['core']for r in t))==1
 for r in rd('rates.csv'):
    if r['case']!='total':continue
    sub=[q for q in t if q['group']==r['group']]
    for side,key in [('M1','old_s'),('integration','new_s')]:
        amount=sum(st.median(float(y['cpu'])for y in sub if y['case']==k and y['side']==side)for k in set(x['case']for x in sub))
        assert abs(amount-float(r[key]))<1.e-10
 times=[[s['group'],'%.4f'%float(s['old_s']),'%.4f'%float(s['new_s']),'%.3f%%'%float(s['ratio'])]for s in rd('rates.csv')if s['case']=='total']
 assert len(rd('instructions.csv'))==20 and all(q['normalized_equal']=='True'for q in rd('instructions.csv'))
 assert len(rd('native.csv'))==14 and len(rd('rejection.csv'))==12
 assert all('PASS'in (R/f'cli{i}.log').read_text()for i in [1,2,3])
 assert (R/'othertags.log').read_text().count('different tag rejected')==6
 assert sum(1 for f in (R/'verify').glob('*/*/*/pass.json'))==14
 assert not any('CabacModelCollect' in s for s in (R/'clean.log').read_text().splitlines())
 write(data/'README.md',f'''# CabacModelTraining 第一版　功能验证记录

[集成报告](../../cabac_model_training/README.md) · [使用方法](../../cabac_model_training/usage.md)

## 离线载荷核对

{table(['组','用途','帧','常规 bin','命中预测','W1 反馈事件','初值 B','微调 B','相对初值'],sums)}

每行合计两段，各自权重为 1。训练集使用 BasketballDrill LB_HIGH，起点 192，8 帧，QP27，以及 Johnny RA_HIGH，起点 352，33 帧，QP37。验证集为 RaceHorsesC 的同一裁剪画面在 LB9 和 RA41 下的两段，QP37。测试集为 BQMall LB32 与 Johnny RA33，均从 64 开始，QP37。均为历史 Current 数据，非新片名。表内 B 为整数 CABAC 子流的字节数，不含其它语法和 NAL 封装开销。训练、验证及测试不相加。

[逐流回放与回编校验](raw.csv) · [微调候选和耗时](candidates.csv)。每组 6 条记录。seed_rows、tuned_rows、recompiled_rows 是逐 bin 预测行与子流重置位置的 64 位校验值。回编采集后另逐行核对实际请求值。CPU 秒只计单次命令行拟合、复核和导出，不含编码及轨迹采集。

## 原生短窗

{table(['组','配置','原模型 B','新模型 B','载荷差 B','新增标识 B','完整码流差 B'],out)}

原生输出为完整码流字节数。仅在这六个点，完整码流差恰为两项之和。不能据此忽略其它序列的防竞争字节。另测宏 0。初值模式下 8 个短测工作点与 E10-M1 相同宏的码流逐字节一致，训练版 6 个点单独回编。14 个点编码重建、独立解码和 Current 对应样本均相同。每个 RA 点另从 CRA 起解 9 帧。跨初值与微调版本的 12 个拒绝检查、不同微调权值的同组 6 个拒绝检查均通过。

[原生结果与指纹](native.csv) · [原版和微调版互拒、拒收实验输入](rejection.csv)

## 关闭采集的复杂度

{table(['宏','原 M1 秒','集成后秒','相对原 M1'],times)}

每项对照均为该组自身原版，不代表相对 Current 的算法复杂度。BQMall 与 Johnny，LB32 QP27、RA33 QP37，逻辑核 4，预热后 4 轮同点交替。先按点取进程 CPU 时间中位数再累加。128 次计入的解码均核对逐帧 MD5。

[计时记录](timing.csv) · [逐点与总计](rates.csv) · [热点函数静态对照](instructions.csv) · [工程改动与源文件指纹](changes.csv)
''')
 write(doc/'README.md',f'''# CabacModelTraining 第一版　固定结构权值微调

[构建、采集、微调和导出](usage.md) · [功能、载荷、重建与时间](../results/cabac_model_training/README.md) · [上轮冻结版本](../atg_e10_mixed/README.md)

以 E10-M1 独立包为父版。独立构建目标 CabacModelTraining 支持 VRM-L-M1、W1 和 J3-Add-M1。原 CabacTraining 保留。交付工程始终带原始三组权值，宏 3 为默认。W1 只在测试副本中尝试更新。完整工程与增量包分开交付，增量包含根目录 CMakeLists.txt，需在配套的 M1 工程根目录覆盖。不能直接覆盖用户自行改过的同名文件。

| 文件 | SHA-256 |
|---|---|
| E10-M1 原包 | `{sha(B/'e10-mixed/source.zip')}` |
| 完整工程 | `{a['CabacModelTraining-HHI.zip']['hash']}` |
| 增量包 | `{a['CabacModelTraining-M1-patch.zip']['hash']}` |
| 冻结权值 E10ModelWeights.inl | `{sha(weights)}` |

## 采集边界

常规编解码程序没有数据采集入口。可选的 CabacModelCollect 使用单独编译的 Contexts、BinDecoder 和 CABACReader 目标文件。只有该目标启用 CM_COLLECT。实际符号从 Current 算术区间读出，所选组从同一入口产生自己的预测和状态。输入必须是兼容的重训练 Current 码流。原有逐上下文数据没有保留跨上下文顺序、节点元数据、实际地址和子流边界，不能直接代入。

CMTRACE1 用小端整数记录结构标识、组、初值指纹、输入流指纹、子流重置、原始概率行、实际请求行、真值、原始加性偏置、表号和地址、整数比例以及校准槽。编码中未查表的常规位也保留。旁路符号不改变区间宽度，按子流记录其长度。额外保留对齐、未终止事件、终止位置和原始载荷字节数。读入时检查范围、完整性、结构版本以及流内校验值。

## 如何保持实际概率路径

- 组 1 对 151 张表的有符号权值进行微调。以 48 为中心，累加后裁剪到 0～96。
- 组 2 复用 286 张四位表，按真实 QP 路径记录命中的前缀和整数移位。六个反馈槽按原次序在每个子流起点清空。重放调用原有 Moment 和 parallel 计算实际整数行，使用候选本身的行及真值更新反馈。相位 15 的发布与原实现保持一致。
- 组 3 复用 292 张四位表和 62 张八位表，汇总后按原四分之一刻度转入同一赔率映射。表地址不接受此前表的输出，保留纯加性结构。

利用固定地址的前提是当前三组的地址仅依赖已确定的语法、参考结构、既有原始概率状态和原路径历史。W1 的历史使用原始行，校准影响最终概率与后续校准，不反向决定表地址。若将来用校准输出决定地址、改变二值化或接入 RDO，必须重新设计轨迹并开展真实闭环实验。

## 整数微调与验收

令当前区间宽度为 R，真实符号占据的子区间宽度为 W。单次表项的近邻改动按 log2(W新 / W旧) 累计候选节省量。使用真实量化、裁剪和校准入口，减去相对初值的二次惩罚。只允许落在四位无符号或八位有符号范围内的更新。局部估计不能覆盖后续区间和反馈的变化。按估计收益排序组合，若不通过则将组合大小减半并重放，直到找到训练集上加权归一化移位总数严格下降、加权载荷字节不增加的更新，或者保留原权值。没有全局最优保证。

拟合按文件流式读入。train 决定更新。valid 默认只报告，显式 --require-valid 时会拒绝加权验证载荷回退的输出。test 仅在 evaluate 时计价。示例两轮微调在三组训练载荷上分别节省约 0.127%、0.397%、0.028%，测试载荷却分别增加约 0.547%、0.511%、0.029%。三个示例都被可选验证保护拒绝。这些是训练工具的功能检查，不能视为新版本编码收益，故没有替换原模型。

## 集成验证

最终工程含 1,315 个构建及源文件，增量包 27 项，覆盖后逐文件比对一致。初次打包遗漏 thirdparty，已补齐并重新在干净目录执行 make -j，确认训练器、原 CabacTraining、普通编解码与分析器正常构建。默认构建未包含采集器。额外构建采集器后运行三组命令行自检、原权值回写、独立微调、串接三组选组更新、回编和 18 条样本核验。

改变某组的权值时使用该组新的 16 位标识和 64 位指纹，每次 SPS 增加 8 字节。原权值保持原标识。20 个核心函数在消除重定位、地址差异后指令一致，普通编解码器中未发现采集符号。关闭采集时，各组解码总计相对原 M1 的比例为 99.56%、99.84% 和 99.60%。波动范围内未见明显额外开销。没有单独做大规模编码端计时。

## 给脚本窗口的实验需求

1. 轮次与源码　CabacModelTraining 第一版，文档分支 codex/atg-training，程序和补丁身份见上表。
2. 方法与顺序　重训练 Current 生成输入，按组采集，离线微调，输出到独立候选目录，重新构建，核对版本与重建。
3. 对照与通道　每组冻结 M1 与该组更新版。运行时不按配置切换权值。
4. 测试矩阵　用途、窗口和 QP 见数据记录。仅用于功能验证。
5. 程序与产物　原生编解码、CabacModelCollect、CabacModelTraining、分组清单、模型指纹及完整重建核验。
6. 写表与回传　保留初值和候选的载荷、完整码流长度及配对计时。没有四点曲线，不登记 BD-rate。
7. 本轮验收　已完成本地短窗检查，不提交服务器或正式全帧任务，不修改 E10-M1 独立交付包。
''')
 intro(docroot/'README.md','- 2026-12-20 · [E10-M1','- 2026-12-20 · [CabacModelTraining 训练程序与模型导出](cabac_model_training/README.md) · [核对记录](results/cabac_model_training/README.md)')
 intro(docroot/'results/README.md','- [E10-M1','- [CabacModelTraining 三组导出、回编和计时数据](cabac_model_training/README.md)')
 intro(docroot/'TS_Predictor_Results_Ledger.md','## 2026-12-20 · E10-M1','''## 2026-12-20 · CabacModelTraining 第一版

[微调与回放、原生结果](results/cabac_model_training/README.md)。三组各 6 个样本的预测行和载荷复核通过。原版宏 0～3 与微调版 1～3 在 LB9、RA41 共 14 点，350 帧原生重建核验一致。无新增四点曲线，Y、U、V 及加权 BD-rate 均未测。''')
 intro(docroot/'TS_Predictor_Experiment_Log.md','## 2026-12-20 · E10-M1','''## 2026-12-20 · CabacModelTraining 第一版

[实现与交接](cabac_model_training/README.md) · [验证记录](results/cabac_model_training/README.md)。使用独立采集程序、统一整数权值格式和完整重放验收，覆盖 W1 校准反馈。三组小样本均有训练与验证分离后的回退，交付仍保留冻结 M1。旧包不变。''')
 print('PASS docs, raw, timing, checks')
if __name__=='__main__':main()
