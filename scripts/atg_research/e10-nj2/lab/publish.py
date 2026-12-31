from report import *
base='0046eecd181f2f1d9407323ef310bc5bb2d75f5d'
out=results/'nj2';textfile=d/'atg_e10_mixed/nj2_results.md'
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
 fns=('catalog register key links modes design dictionaries resources membership activity attribution cases points summary direct curves '
      'trained_tables fields bvi capture dev_training proposal_training second_training final_training budgets frontier pilot_dev second_dev '
      'identity replay timing rounds elapsed cpu jitter decode native packages changes files off repeat collector_check pair_repeat '
      'factor_spec factor_training factor_modes factor_points factor_curves factor_direct support '
      'later_cases later_points later_curves later_summary later_proof later_decodes').split()
 for k in fns:
  f=tables/(k+'.csv');safe(out/f.name,f.read_text())
 h=(release/'NJ2.md').read_text().split('\n',1)
 safe(textfile,h[0]+'\n\n[配额与时耗](../results/atg_e10_mixed/nj2/key.csv) · [开关](../results/atg_e10_mixed/nj2/catalog.csv) · [数据与来源](../results/atg_e10_mixed/nj2/README.md) · [前一轮 NJ1](nj1_results.md)\n'+h[1])
 safe(out/'README.md',"""# NJ2　N1 固定 56 表预算的多任务权值训练

[技术报告](../../../atg_e10_mixed/nj2_results.md) · [关键方案](key.csv) · [350 个实际开关](catalog.csv) · [N 系列编号](register.csv)

## 读取范围

- [模式](modes.csv)、[逻辑名称与共享](links.csv)。R 是原组三 R1 的完整 N1，H 为上一轮高收益候选，Pr 为上一轮均衡方案。M30 和 M34 的完整 N1 分别为 6 与 8。minus1 只开后三项。Signed 与 M30 复用相同物理版本。实验身份以 NJ2-modes.csv 为准。宏值不能当作不同工程通用的编号。
- [48 点清单](cases.csv) · [16,800 条逐点重放](points.csv) · [逐序列曲线](curves.csv) · [直接积分比较](direct.csv) · [对原版及整体摘要](summary.csv) · [独开、末加及替换](attribution.csv)。主、补、追加窗口分别评价。LB_HIGH 32 帧，RA_HIGH 33 帧。每片 QP 22、27、32、37，分量按 ts_results_ledger.sequence_result 的 PCHIP，6∶1∶1 后在每个片组等权。没做全帧、没用外推点。源流和候选共用 Y/U/V PSNR。ref_rate 与 rate 以 kbit/s 计。signed 百分数 1 表示 1%。增量以指定参考重算。Shapley 归因为对 Current 的 BD-rate 数值差按顺序分配，单位百分点。
- [扩展复核点位](later_cases.csv) · [逐点](later_points.csv) · [分片](later_curves.csv) · [分组汇总](later_summary.csv) · [地址核对](later_proof.csv) · [普通解码](later_decodes.csv)。冻结后再复用 LB 的三片与 RA 的 BQSquare。LB7 对 C/E 七片各取一段，RAC 对 RA 四条 C 类片各取一段，newLB 和 newD 只看后验复核点。分组有重叠，不作独立重复。末尾 D 片单列。
- [R1 地址函数](fields.csv) · [BVI 来源及分组](bvi.csv) · [候选设计](design.csv) · [约束比较](budgets.csv) · [开发前沿](frontier.csv) · [首轮筛选](pilot_dev.csv) · [复核筛选](second_dev.csv)。开发名义费用单位为每百万 N1 事件的估计比特变化，不直接当作实测 BD-rate。6 个 BVI 开发源用于预算选择，最终 29 源一同重拟合。实际评价片源独立于 BVI。
- [初筛记录](dev_training.csv) · [地址候选](proposal_training.csv) · [复核](second_training.csv) · [定点重拟合](final_training.csv) · [字典与指纹](dictionaries.csv) · [系数和共享任务](trained_tables.csv) · [复现文件哈希](repeat.csv) · [采集重建](collector_check.csv)。K06 为 M30 共享字典，K10 为 M34。q、hv、bt 分别对应后三项。模型只另行交付，不提交原始权值。
- [实际物理表归属](membership.csv) · [表数和权值量](resources.csv) · [各任务读取](activity.csv) · [同单元共享](support.csv)。active 分母仅计选中语法事件，regular 分母为所有常规事件。R 原模型在回放器中使用缓存概率行，计数按同一原版 30/26 张实际路径恢复，逐点回查 NJ1。未将所有程序驻留表合算为单模型的开销。
- [固定支撑对照定义](factor_spec.csv) · [权值重估](factor_training.csv) · [分析用编号](factor_modes.csv) · [逐点](factor_points.csv) · [分片](factor_curves.csv) · [直接比较](factor_direct.csv)。固定同一开关集合，控制幅度和方向。这些编号只用于离线重放。
- [CPU 汇总](timing.csv) · [逐点](elapsed.csv) · [逐轮](rounds.csv) · [参考波动](jitter.csv) · [进程记录](cpu.csv)。main 六轮，joint、rear、single 和 integration 两轮。round 0 为预热。逐点中位数后求和作比。同一条原 R 流在 ER1、FD2 和 NJ2 的运行标识不同，数据按程序摘要分别登记。额外窗口未计时。
- [事件输入](capture.csv) · [整数逆校验](replay.csv) · [2,160 份原版身份](identity.csv) · [原生编码小样](native.csv) · [普通解码](decode.csv) · [代码变化](changes.csv) · [构建指纹](files.csv) · [宏 0 语法检查](off.csv) · [交付压缩包摘要](packages.csv)。表内均为派生记录。项目源码、输入视频、原始轨迹、程序与模型不在本目录。
""")
 def insert(f,where,line):
  s=load0(f);k=s.rfind('\n',0,s.index(where))+1
  safe(f,s[:k]+line+'\n\n'+s[k:])
 insert(d/'README.md','atg_e10_mixed/nj1_results.md','- 2026-12-27 · [NJ2 56 表预算内的 N1 多任务联合权值](atg_e10_mixed/nj2_results.md) · [结果明细](results/atg_e10_mixed/nj2/README.md)')
 insert(docs/'README.md','nj1_results.md','2026-12-27 · [NJ2 多任务权值训练](nj2_results.md) · [流程及数据](../results/atg_e10_mixed/nj2/README.md)')
 insert(d/'results/README.md','atg_e10_mixed/nj1/README.md','- 2026-12-27 · [NJ2 N1 联合训练](atg_e10_mixed/nj2/README.md)')
 insert(results/'README.md','nj1/README.md','2026-12-27 · [NJ2 共享表与实测成本](nj2/README.md)')
 f=docs/'n_experiment_numbers.md';s=load0(f)
 assert len(get('register'))==1470
 safe(f,s.replace('**现行清单**','**现行清单**　[1,470 个 N 系列编号](../results/atg_e10_mixed/nj2/register.csv) · [NJ2 开关](../results/atg_e10_mixed/nj2/links.csv) · [报告](nj2_results.md)\n\nNJ2 继承 1,212 个编号，新增 258 个 N1 编号。跨家族整合保留短名。重复开关按物理身份去重，原有编号对应的 NJ2 宏请查本轮 links.csv。\n\n**截至 NJ1 的清单**',1))
 text=['## 2026-12-27 · NJ2 N1 多任务训练与固定容量比较','','LB_HIGH 32 帧、RA_HIGH 33 帧、QP22/27/32/37。主窗 BQMall、Johnny。补窗 LB BasketballDrill、FourPeople，RA RaceHorsesC、BlowingBubbles。追加窗 LB BasketballDrill、Johnny，RA BasketballDrill、PartyScene。350 模式 × 48 点，共 16,800 个整数重放记录。另列扩展复核及固定开关机制对照。无补点，未做正式全帧。','','[数据与范围](results/atg_e10_mixed/nj2/README.md) · [逐点](results/atg_e10_mixed/nj2/points.csv) · [直接对照](results/atg_e10_mixed/nj2/direct.csv) · [扩展复核](results/atg_e10_mixed/nj2/later_summary.csv)','','| 片组 | 方法 | 配置 | 参考 | Y | U | V | 6∶1∶1 |','|---|---|---|---|---:|---:|---:|---:|']
 for r in get('direct'):
  if r['trial']in ('R-ALL','H-ALL','M30-ALL','M34-ALL','R-minus1','H-minus1','M30-minus1','M34-minus1','PrM-ALL')and r['ref']=='Current':
   text.append(row([panel[r['window']],r['trial'],r['cfg'],r['ref'],*[pc(r[k],5)for k in led.BD]]))
 insert(d/'TS_Predictor_Results_Ledger.md','## 2026-12-27 · NJ1','\n'.join(text))
 put(root/'work/pubmarks.json',{str(q.relative_to(m)):sha(q)for q in tracked})
 put(root/'work/allow',''.join(str(q.relative_to(m))+'\n'for q in sorted(tracked)))
 for q in tracked:
  if q.suffix=='.md':
   for x in re.findall(r'\]\(([^)]+)\)',q.read_text()):
    if 'nj2/'in x or q==textfile or q.parent==out or 'nj2_results.md'in x:assert (q.parent/x).is_file(),(q,x)
 print('docs',len(tracked))
if __name__=='__main__':publish()
