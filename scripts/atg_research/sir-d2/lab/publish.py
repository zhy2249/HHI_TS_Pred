from base import *
ref='8fd1d5d7206e4428007dc1c99f38d59201eee9f8'
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode()
assert git('rev-parse','HEAD').strip()==ref and git('branch','--show-current').strip()=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')
target=docs/'atg_e10_mixed';data=directory/'sir_d2'
edits={}
def insert(f,token,txt):
 s=git('show',ref+':'+str(f.relative_to(m)))
 assert f.read_text()==s,f
 j=s.rfind('\n',0,s.index(token))+1
 edits[f]=s[:j]+txt+'\n\n'+s[j:]
name=target/'sir_d2.md'
title,body=(release/'SIR-D2.md').read_text().split('\n',1)
edits[name]=title+'\n\n[费用对照](../results/atg_e10_mixed/sir_d2/scorecard.csv) · [资源和分支数据](../results/atg_e10_mixed/sir_d2/README.md) · [SIR-D1 前期结论](sir_d1.md) · [九方向](nj3_tasks.md)\n'+body
for k in 'cases availability scorecard footprint main matched sharing packet sensitivity example'.split():
 edits[data/(k+'.csv')]=(t/(k+'.csv')).read_text()
key=['tI_F8','rH25_18','uH25_28','cY11','cX14','uH13_17','kH25_28','soft2_08']
for k in ['estimates','branches','perseq','perqp']:
 keep=[q for q in get(k) if q['method']in key and (k!='branches'or q['sample']=='both')and(k!='perqp'or q['sample']in['both','LB7','RAC'])]
 save(work/(k+'.csv'),keep);edits[data/(k+'.csv')]=(work/(k+'.csv')).read_text()
edits[data/'README.md']='''# SIR-D2　按共同条件构造上下文与概率响应

[理论与结论](../../../atg_e10_mixed/sir_d2.md) · [上轮共享历史](../sir_d1/README.md) · [旧轨迹 Current 参考](../nj3/q2/points.csv)

本目录只登记从既有数据得到的统计量。没有新增视频测试，未新增分量或 6∶1∶1 BD-rate，也没有新计时。分析材料中的脚本、图像文件与模型数值不随本目录同步。

## 阅读顺序

- [scorecard](scorecard.csv) 给出 55 个数值候选的两配置对照。core 是预冻结组，extension 是后续复核。main 与 extra 各配置各 8 点，saving 为两窗合并后按 16 点平均，parent 为 567，base508 为旧对照。retained 是两个平均节省量之比。kl 为同分母下相对旧预测的逼近费用。全部以百分数为单位，change 为百分点，正数表示节省更多。
- [main](main.csv) 为 42 个有统一紧凑格式的候选列出主窗、追加与合并结果。计算量按全部常规事件加权。drop_union 相对可消重的旧判断。drop_lookup 按一次寻址，drop_reads 还计共享码本，drop_acc 单独计算累加项。
- [footprint](footprint.csv) 为打包后各细目的位数，responses 和 packed 以 B 为单位。后者包含条件、连线、门控、常数和公共概率映射，未包含外部特征产生代码及动态缓存。SHA-256 是相应的离线参数身份。
- [matched](matched.csv) 比较同条件的共享与独立整数响应，kH 对齐响应预算，kA 还考虑翻转位空间。[sharing](sharing.csv) 为真实编号访问分布。[packet](packet.csv) 为按 64 位布线的理论操作数及额外掩码成本。[example](example.csv) 为三个取自同一轨迹的事件，按五个模型给出计算结果。
- [cases](cases.csv) 登记 64 个工作点原始码量、PSNR 和来源指纹。[availability](availability.csv) 中 full 为 1 表示全部 354 项有输入。在该范围，完整四点共 32 点，余下 4 点不参与平均。common 对全部 64 点一致替换 232 项，另 122 项固定不动。restricted 取 LB7 或 RAC。local_ret 只评价替换区域。mixed 才含保持不变的其余项。
- [estimates](estimates.csv) 为主要候选的逐点名义值。[perseq](perseq.csv) 和 [perqp](perqp.csv) 列出相应分层。[branches](branches.csv) 是完整 32 点上九个方向的单独贡献，局部 B 不含公用字典。[sensitivity](sensitivity.csv) 按窗口和片源逐项剔除。工作簿和离线复核包中另有完整明细。

tI_F8 精确还原 567。rH25_18 为推荐的单级整数格。uH25_28 和 uH13_17 分别为四值与双值共享字典。kH25_28 与四值共享版对齐响应预算。cX14 用布尔字符，cY11 在字符与四位格之间竞争。soft2_08 重新学习条件组合。所有模型不按 LB/RA 分开部署。
'''
insert(docs/'README.md','(atg_e10_mixed/sir_d1.md)','- 2026-12-28 · [SIR-D2 共享条件与联合响应的数学重构](atg_e10_mixed/sir_d2.md) · [存量数据](results/atg_e10_mixed/sir_d2/README.md)')
insert(target/'README.md','(sir_d1.md)','2026-12-28 · [SIR-D2 统一上下文、条件与读出](sir_d2.md) · [逐点费用和存储](../results/atg_e10_mixed/sir_d2/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d1/README.md)','- 2026-12-28 · [SIR-D2 名义费用和条件读取](atg_e10_mixed/sir_d2/README.md)')
insert(directory/'README.md','(sir_d1/README.md)','2026-12-28 · [SIR-D2 的离线结果和等预算比较](sir_d2/README.md)')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-28 · SIR-D1','''## 2026-12-28 · SIR-D2 数值复核

沿用 NJ3-Q2 的 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37 共 64 个历史点。36 点具备全部输入，其中 32 点成套。仅登记存量事件的名义费用，无新增 Y、U、V、6∶1∶1 BD-rate 和编解码时间。[覆盖和结果](results/atg_e10_mixed/sir_d2/README.md) · [旧参考点](results/atg_e10_mixed/nj3/q2/points.csv)。''')
for path,txt in edits.items():
 if path==name or path.parent==data:
  assert not path.exists()
  assert not re.search(r'/(home|mnt|tmp)/|password\s*=|api[_-]?key\s*=',txt,re.I)
 if path.suffix=='.md':
  for link in re.findall(r'\]\(([^)]+)\)',txt):
   if not link.startswith('https://')and (path==name or path.parent==data or 'sir_d2' in link):
    assert (path.parent/link).resolve().is_file() or (path.parent/link).resolve()in edits,link
for f,y in edits.items():f.parent.mkdir(exist_ok=True,parents=True);write(f,y)
write(work/'allow',''.join(x+'\n'for x in sorted(str(f.relative_to(m))for f in edits)))
print(len(edits),'review documents')

