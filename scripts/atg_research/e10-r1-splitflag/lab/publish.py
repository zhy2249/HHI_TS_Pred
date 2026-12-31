from report import *
base='448fa961037e24e9df79f4262d8f44723baf2182'
out=rd0/'sf1';textfile=d/'atg_e10_mixed/sf1_results.md'
tracked=[]
def git(*args):return subprocess.check_output(['git','-C',str(m),*args])
def load0(f):return git('show',base+':'+str(f.relative_to(m))).decode()
def safe(f,s):
 if f.exists():
  if f.parent==out or f==textfile:assert (root/'work/pubmarks.json').exists() and rd(root/'work/pubmarks.json').get(str(f.relative_to(m)))==sha(f),f
  else:
   assert f.read_text()==load0(f)or ((root/'work/pubmarks.json').exists()and rd(root/'work/pubmarks.json').get(str(f.relative_to(m)))==sha(f)),f
 s=s.rstrip()+'\n';assert not re.search(r'/(?:home|mnt|tmp)/|[a-z]:\\|password\s*=|api[_-]?key\s*=|auth[_-]?token\s*=',s,re.I),f
 assert not any(x.endswith(' ') for x in s.splitlines())if f.suffix=='.csv'else True
 put(f,s);tracked.append(f)

def publish():
 assert git('rev-parse','HEAD').decode().strip()==base and git('branch','--show-current').strip()==b'codex/atg-e10-mixed'
 assert not git('diff','--cached','--name-only')
 names0=('catalog all_modes register cases rd rd_summary rd_curves rd_direct rd_increments '
  'families_ablation inventory swaps bvi bvi_alignment bvi_screen model_identity '
  'diag_sets diag_margins diag_attribution factor_direct factor_curves factor_plan factor_points '
  'timing rounds elapsed variation cpu precision precision_points balance '
  'native ext_native native_u6 decode ext_decode correction changes builds packages off').split()
 for name in names0:
  f=tables/(name+'.csv');safe(out/f.name,f.read_text())
 h=(release/'SF1.md').read_text().split('\n',1)
 safe(textfile,h[0]+'\n\n[模式与编号](../results/atg_e10_mixed/sf1/catalog.csv) · [独立及增量](../results/atg_e10_mixed/sf1/rd_summary.csv) · [十轮复核](../results/atg_e10_mixed/sf1/precision.csv) · [完整索引](../results/atg_e10_mixed/sf1/README.md) · [原 FD2](fd2_results.md)\n'+h[1])
 safe(out/'README.md',"""# SF1 · N1 SplitFlag 表级交叉

[算法报告](../../../atg_e10_mixed/sf1_results.md) · [214 模式清单](catalog.csv) · [完整开关](all_modes.csv) · [N 系列累计编号](register.csv) · [FD2 参考](../fd2/README.md)

## 范围与单位

- [点位与来源](cases.csv) 包含三个窗口各 16 个重训练 Current 参考点。LB_HIGH 32 帧、RA_HIGH 33 帧。主窗 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。追加窗 LB 为 BasketballDrill、Johnny 的其他位置，RA 为 BasketballDrill、PartyScene。各为四个 QP 22、27、32、37。主、补各 214 模式，追加 47 模式。没有补点。各窗分开，不作正式全帧结论。
- [全部逐点](rd.csv) 7,600 条固定决策整数重放，给出码流哈希、比特、kbit/s、同重建 Y/U/V PSNR 与 Current 参考。按 case、short 和窗口关联。计算取项目 ts_results_ledger.sequence_result 逐分量 PCHIP、逐片 6∶1∶1、配置内两片等权。百分数字段 1 表示 1%。[逐片对照](rd_curves.csv) · [3,742 个直接对比](rd_direct.csv) · [对 Current 和同范围基准的汇总](rd_summary.csv)。
- [三组原表](model_identity.csv) · [82 张表地址](inventory.csv) · [既有 BVI 地址](bvi.csv) · [45 条补齐核对](bvi_alignment.csv) · [1,560 组单表替换](swaps.csv) · [多表选型](bvi_screen.csv)。bvi 的 abc 标记最初能否直接对齐，值为 0 的已通过 bvi_alignment 补齐。swaps 的 sqrt 列是按样本数平方根加权的每百万个 SplitFlag 名义费用变化，非码流节省。bvi_screen 内的编号是内部选表序号，与编码模式不同。R1 过去在这批源上做过权值拟合，本次未重新训练。
- [来源子集映射](families_ablation.csv) · [联合与末加](rd_increments.csv)。同一组表若已经测试，复用原有模式。末加比较使用 after 对 before 的直接曲线，实际列名为 trial 与 ref。每个常规 bin 单次投影。A、B、C 为纯时域、非时域、联合来源。
- [T9 子集](diag_sets.csv) · [逐背景比较](diag_margins.csv) · [顺序平均归因](diag_attribution.csv)。shapley_pp 单位为百分点。[分块规则](factor_plan.csv) · [288 条分块点](factor_points.csv) · [分块分片曲线](factor_curves.csv) · [直接比较](factor_direct.csv)。301～306 只用于重放归因。K 为保留部分，O 为原移除部分，A 为换入部分。
- [解码 CPU 比](timing.csv) · [逐点](elapsed.csv) · [逐轮](rounds.csv) · [参考波动](variation.csv) · [计时核验](cpu.csv)。head、more、scope 为首版 149 模式构建，ext 为扩展 214 模式构建。round 0 是预热。[独立六轮顺序平衡](balance.csv) · [合并十轮](precision.csv) · [合并逐点](precision_points.csv)。FD2 为前轮解码器运行原联合 SplitFlag 码流，C 为本轮解码器运行同一条流，Current 为原始参考。计时按点取中位数后再求和计算比例。空白不代表时间为零。
- [首版原生短测](native.csv) · [扩展版互验](ext_native.csv) · [U6 原生短测](native_u6.csv) · [首版解码](decode.csv) · [扩展解码](ext_decode.csv) · [首次发现并修复的依赖遗漏](correction.csv)。编译宏 JVET_BJUT_SF1_MODE。参见 [构建文件摘要](builds.csv)、[改动文件](changes.csv)、[宏 0 语法检查](off.csv)、[交付包校验值](packages.csv)。本仓库只登记文档及派生表，源码、验证程序另行交付。
""")
 def add(f,where,info):
  s=load0(f);i=s.rfind('\n',0,s.index(where))+1
  safe(f,s[:i]+info+'\n\n'+s[i:])
 add(d/'README.md','atg_e10_mixed/fd2_results.md','- 2026-12-27 · [SF1 冻结 R1 的 SplitFlag 表级交叉](atg_e10_mixed/sf1_results.md) · [214 模式明细](results/atg_e10_mixed/sf1/README.md)')
 add(pub/'README.md','fd2_results.md','2026-12-27 · [SF1 SplitFlag 表级交叉](sf1_results.md) · [独立、联合与增量](../results/atg_e10_mixed/sf1/README.md)')
 add(d/'results/README.md','atg_e10_mixed/fd2/README.md','- 2026-12-27 · [SF1 SplitFlag 冻结表交叉](atg_e10_mixed/sf1/README.md)')
 add(rd0/'README.md','fd2/README.md','2026-12-27 · [SF1 冻结 R1 SplitFlag 交叉与复测](sf1/README.md)')
 f=pub/'n_experiment_numbers.md';s=load0(f)
 assert len(get('register'))==987
 safe(f,s.replace('**本轮清单**','**现行清单**　[987 个 N 系列编号](../results/atg_e10_mixed/sf1/register.csv) · [SF1 模式与开关](../results/atg_e10_mixed/sf1/catalog.csv) · [表级交叉报告](sf1_results.md)\n\n沿用 FD2 的 859 个编号。SF1 为 N1 的族内开关新增 128 个编号。跨家族整合使用 SF1 短名，旧编号对应的宏与新工程切换值分列，切换 SF1 以本轮模式清单为准。\n\n**截至 FD2 的清单**',1))
 section=['## 2026-12-27 · SF1 冻结 R1 SplitFlag 查表级交叉','','LB_HIGH 32 帧、RA_HIGH 33 帧，各窗口配置内两片等权，QP22/27/32/37。主窗为 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。追加窗 LB 为 BasketballDrill、Johnny，RA 为 BasketballDrill、PartyScene。主窗与补窗各 214 模式，追加窗 47 模式，合计 7,600 条整数重放记录。没有补值，未做全帧。','','[来源与定义](results/atg_e10_mixed/sf1/README.md) · [逐点记录](results/atg_e10_mixed/sf1/rd.csv) · [直接比较](results/atg_e10_mixed/sf1/rd_direct.csv) · [分块对照](results/atg_e10_mixed/sf1/factor_direct.csv)','','| 窗口 | 方法 | 配置 | 参考 | Y | U | V | 6∶1∶1 |','|---|---|---|---|---:|---:|---:|---:|']
 for r in get('rd_direct'):
  if r['trial']in ('A','B','C','T7','T9','U6')and (r['ref']=='Current' or r['ref']=='C'and r['trial']=='U6'):
   section.append(row([{'main':'主窗','hold':'补窗','extra':'追加窗'}[r['window']],r['trial'],r['cfg'],r['ref'],*[pc(r[k],5)for k in rate.led.BD]]))
 add(d/'TS_Predictor_Results_Ledger.md','## 2026-12-27 · FD2','\n'.join(section))
 put(root/'work/pubmarks.json',{str(q.relative_to(m)):sha(q)for q in tracked})
 put(root/'work/allow',''.join(str(f.relative_to(m))+'\n'for f in sorted(tracked)))
 for q in tracked:
  if q.suffix=='.md':
   for u in re.findall(r'\]\(([^)]+)\)',q.read_text()):
    if 'sf1/'in u or q==textfile or q.parent==out or 'sf1_results.md'in u:assert (q.parent/u).is_file(),(q,u)
 print('docs',len(tracked))
if __name__=='__main__':publish()
