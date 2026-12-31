from shared import *
import ts_results_ledger as ledger
D=W/'docs/experiments';doc=D/'atg_e10_mixed';data=D/'results/atg_e10_mixed'
def table(a,b):return '\n'.join(ledger.markdown_table(list(map(str,a)),b)).strip()
def fmt(value,digits=4):
 v=float(value)
 return ('%+.*f%%'%(digits,v))if abs(v)>=.5*10**(-digits)else ('%.*f%%'%(digits,0))
def bd(x):return [fmt(x[k])for k in ledger.BD]
def plan_external():
 ext=R/'external';summary=rows(ext/'summary.csv')
 headers=['工作簿','配置','类别','片数','Y','U','V','6:1:1','编码 CPU 比','解码 CPU 比']
 t=table(headers,[[x['group'],x['config'].upper(),('C/E' if x['config']=='lb'else 'C/D')if x['cl']=='all'else x['cl'],x['n'],*bd(x),'%.2f%%'%float(x['sum_enc_pct']),'%.2f%%'%float(x['sum_dec_pct'])]for x in summary])
 q=rows(ext/'curves.csv')
 stree=table(['配置','类别','序列','v1','v2','v3'],[[r['config'].upper(),r['cl'],r['sequence']]+[fmt(next(x['bd_611_pct']for x in q if x['group']==str(i)and x['config']==r['config']and x['sequence']==r['sequence']))for i in range(1,4)]for r in q if r['group']=='1'])
 four=rows(ext/'qp_avg.csv')
 m=table(['配置','类别','工作簿','22','27','32','37'],[[cfg.upper(),'C/E'if cfg=='lb'else 'C/D',i]+[fmt(next(x['bd_611_pct']for x in four if x['group']==str(i)and x['config']==cfg and x['cl']=='all'and x['qp']==str(q)))for q in qps]for cfg in ['lb','ra']for i in range(1,4)])
 put(data/'workbooks.md',f"""# 用户提供的原三组工作簿

[文件名与 SHA-256](external_catalog.csv) · [逐点数据及原行号](external_points.csv) · [逐片曲线](external_curves.csv) · [分组](external_summary.csv) · [逐 QP 分量](external_qp.csv) · [分组逐 QP](external_qp_avg.csv) · [v3 直接对 v2](external_v3_vs_v2.csv)

按用户给出的顺序登记，v1 对应组 1，v2 对应组 2，v3 对应组 3。仅从原件的 Reference 和 Test 工作表读取数值，不运行宏。三个表各有 LB 28 对、RA 32 对有效测点。全部 180 对的状态均为 pass，三个分量的 PSNR 均与各自参考相同。三份参考曲线的码率和 PSNR 逐点相同。参考时间有差异，按各本自身的 F 列和 G 列配对。未收到阶段配置、程序身份和逐帧原生日志，无法借工作簿独立确认实际宏、服务器范围、采样率和解码哈希。表内未填区域不补点。

## 整体及分类

{t}

BD-rate 先按片名与分量在公共质量区间积分，再按 (6Y+U+V)/8 加权，片名等权。时间为该行全部试验秒数之和除以该行参考秒数之和，Current 为 100%。分组 CSV 另列片名时间比例的算术均值。

## 逐片 6:1:1 BD-rate

{stree}

## 逐 QP 的 6:1:1 BD-rate

{m}

每列仅将该 QP 的实验点代入参考四点曲线，其余三个点保持参考值。不能相加还原整体。以上全部是原版数据，未计入本轮短窗。
""")
def dev_note():
 a=rows('results/dev_summary.csv')
 labels={'parent':'原包','nearest':'统一采样，同侧次图取最近','list':'统一采样，同侧保留列表顺序','fixed':'列表顺序，只更新权值','distance':'只允许用两种 POC 距离替换判断','joint':'混合训练，允许参考几何与相对质量'}
 dat=table(['方法','组 1 LB','组 1 RA','组 3 LB','组 3 RA'],[[name]+[fmt(next(v['avg_fixed_pct']for v in a if v['branch']==k and v['config']==cfg and v['group']==i))for i in ('1','3')for cfg in ('LB','RA')]for k,name in labels.items()])
 put(doc/'selection.md',f"""# 数据隔离与微调选择

[训练、开发和验证清单](../results/atg_e10_mixed/partition.csv) · [开发逐点](../results/atg_e10_mixed/dev_points.csv) · [开发汇总](../results/atg_e10_mixed/dev_summary.csv) · [地址变化](../results/atg_e10_mixed/changes.csv)

初筛曾将 history 当作历史拟合数据。核对原始 E10 训练脚本后，发现实际为 fit 和 transfer。初筛模型全部弃用，最终从原包权值重新训练。Johnny 352 与旧模型训练重叠，改用于训练，验证在本轮看候选测试结果前改到 64。初筛窗口、最终训练和开发都不与验证帧区间相交。旧版开发曾使用过部分片名和位置，用户工作簿也覆盖过相同片名，所以这里的留出只针对本次拟合与选择。不能视为未知内容上的盲测。

## 最终分工

- LB 拟合沿用 13 个 8 帧和 8 个 32 帧点，共 360 帧。RA 取 BasketballDrill 192、PartyScene 96 各四个 QP，另加 FourPeople 320 的 QP37、Johnny 352 的 QP32 和 37。共 11 个 33 帧点，363 帧。每组只保留一套参数。
- 意外重启打断了部分数据采集。FourPeople 320 的 QP27、Johnny 352 的 QP22 和 27 不能提供完整训练信号，全部排除。RA 的 E 类训练覆盖偏向高 QP。验证中断点则重新编码，不以残缺数据替代。
- 开发和机制对照用 RaceHorsesC 128 的 LB32 和 RA33，各 QP27、37，KristenAndSara 448 的 LB32 两点及 PartyScene 320 的 RA65 QP37。均与训练使用不同时间位置。
- 冻结验证为 BQMall 的 LB 64 起 32 帧、RA 256 起 33 帧，Johnny 的 LB 和 RA 均从 64 开始，各 32 和 33 帧。每种配置均测 QP22、27、32、37。Johnny 的 RA QP22 仅复用已经独立核验的原始 Current 码流。没有使用 DQ8 的编码决策或恢复暂停任务。

## 筛选实验

{dat}

这些数值是每个开发点相对 Current 的实际封装码量变化再等权平均。LB 四点、RA 三点分开，未把它们视作四点 BD-rate。所有配置使用相同合法性和选图规则。只更新权值的对照与最终模型使用相同的正则强度 24 和两轮更新。仅用距离的探索版采用较弱的正则强度 16 和地址替换门限 6，因此其与最终方法的差异包含正则化变化，不能单独归因为增加某一字段。

近邻替代不能单独消除 RA 回退，同侧参考中保留列表顺序更能维持 LB。另试了运动端点按列表先后取第一个合法向量，开发结果没有显示出足够优势。最终保留目标端点优先。两组的完整混合版本都能改善 RA，同时在 LB 上比固定地址重训更接近原模型。组 2 的外部 15 条曲线均有收益。考虑到 W1 不用新增时域信息，保留它以形成稳定的非时域对照。

未用四点验证集重新选阈值、权值或方案。若根据本次验证再改模型，这批验证点需重新归为开发数据。
""")
if __name__=='__main__':plan_external();dev_note()
