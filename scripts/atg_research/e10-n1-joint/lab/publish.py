from report import *
base='aa8728415770438a30ea78815203d112e30240f6'
out=results/'nj1';textfile=d/'atg_e10_mixed/nj1_results.md'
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
 names0=('catalog register modes links complete per_task membership resources attribution cases points summary direct curves '
         'banks sources inventory bvi capture corpus independent_pool local joint_score union_proposals selection frontier '
         'timing elapsed rounds variation cpu native decode proof replay changes files packages off release_check').split()
 for key in names0:
  f=tables/(key+'.csv');safe(out/f.name,f.read_text())
 hdr=(release/'NJ1.md').read_text().split('\n',1)
 safe(textfile,hdr[0]+'\n\n[完整 N1](../results/atg_e10_mixed/nj1/complete.csv) · [独立与条件贡献](../results/atg_e10_mixed/nj1/per_task.csv) · [切换与运行编号](../results/atg_e10_mixed/nj1/links.csv) · [逐点及核验](../results/atg_e10_mixed/nj1/README.md) · [上一轮 SF1](sf1_results.md)\n'+hdr[1])
 safe(out/'README.md',"""# NJ1 · R1 四个划分语法的独选与合并

[技术报告](../../../atg_e10_mixed/nj1_results.md) · [19 个完整 N1](complete.csv) · [四个任务](per_task.csv) · [290 个模式](catalog.csv) · [实验编号](register.csv)

## 对照与试验范围

[48 个原始 Current 点](cases.csv) 使用 LB_HIGH 32 帧或 RA_HIGH 33 帧，QP22、27、32、37。main 为 BQMall、Johnny。hold 的 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。extra 的 LB 为 BasketballDrill、Johnny，RA 为 BasketballDrill、PartyScene。main、hold 各 290 模式，extra 为 218 模式。按原始输入位置和指纹关联，没有补点。补窗和追加窗均为旧项目已观察样本。

[逐点](points.csv) 为固定决策精确整数重放的 12,768 条记录。bits 为计费比特，rate 为 kbit/s，ref_bits 和 ref_rate 对应重训练 Current。候选与参考复用相同 PSNR，source 和 digest 是参考与候选文件哈希。按项目 ts_results_ledger.sequence_result 对每片各分量独立 PCHIP 积分，按 6∶1∶1 加权后配置内两片等权。百分数字段 1 表示 1%。[逐片](curves.csv) · [直接比较](direct.csv) · [平均及运算量](summary.csv)。wins 和 ties 按计费量严格下降和相同的点数统计。

## 方法与开关

- [模式](modes.csv) 由 NJ1 工程的 JVET_BJUT_NJ1_MODE 切换。0 回退，17 是交付默认 Pr。units 四个编号对应 [选中的内核](banks.csv) 中 index，依次用于 SplitFlag、SplitQtFlag、SplitHvFlag、Split12Flag。[别名与模式映射](links.csv) 记录 359 个逻辑开关，合并重复后 290 种码流身份。同一名字重复出现说明多个候选共用该子项。R 为原组三，SF 为上一轮 U6，H、B、L 为各子项独选档位。前缀 B 的表号指 W1，与 B 档的含义独立。
- [表号及表达式](inventory.csv) · [R1 权值身份](sources.csv) · [BVI 数据](bvi.csv) · [选型边界](corpus.csv) · [初筛](independent_pool.csv) · [单项复核](local.csv) · [联合内核](joint_score.csv) · [候选分组](union_proposals.csv) · [预算选择](selection.csv) · [前沿](frontier.csv)。fit 和 check 列为开发样本每百万个 N1 事件的加权名义费用变化，不属于实际编码率。均未改动 R1 的权值。
- [物理表共享](membership.csv) · [去重预算](resources.csv) · [背景及贡献](attribution.csv)。alone 是单开对 Current，vs_old 是同范围对原对应项，last 是对去掉本项的直接比较，drop 反向，in_original 为只把该项放回原 N1 相对 R 的直接比较。without_header 仅用于单开信令诊断。shapley_pp 是直接对 Current 的数值在所有顺序上的平均边际，单位为百分点。缺少完整子集时留空。

## 解码与工程验收

- [平均时间](timing.csv) · [逐点](elapsed.csv) · [分轮](rounds.csv) · [参考波动](variation.csv) · [进程派生记录](cpu.csv)。主窗单点固定 CPU 核，交替测量，逐点中位数求和后相除。round 0 预热，排除出正式时间。main 为六轮，joint、single 和 integration 均为两轮筛选。ER1 和 FD2 为旧程序，R-ALL 为本次同程序参照，三者读取同一条原 N1 码流。无独立计时的开关不补值。
- [事件地址核对](capture.csv) · [逆校验与程序指纹](replay.csv) · [1,328 条历史参照](proof.csv) · [前缀和整窗解码](decode.csv) · [原生小样](native.csv)。原生 LB 5 帧、RA 41 帧均用 RaceHorsesC 128×128 片段，QP37。阶段内未开展正式全帧试验。
- [源文件摘要](files.csv) · [源码变化](changes.csv) · [独立交付包摘要](packages.csv) · [宏 0 语法检查](off.csv) · [干净目录构建后核验](release_check.csv)。首版默认 8，交付默认 17。仓库仅存报告和派生结果，源码与本地数据复算脚本分开交付。
""")
 def insert(f,where,line):
  s=load0(f);i=s.rfind('\n',0,s.index(where))+1
  safe(f,s[:i]+line+'\n\n'+s[i:])
 insert(d/'README.md','atg_e10_mixed/sf1_results.md','- 2026-12-27 · [NJ1 四项划分独立优化与共享预算](atg_e10_mixed/nj1_results.md) · [290 个模式明细](results/atg_e10_mixed/nj1/README.md)')
 insert(docs/'README.md','sf1_results.md','2026-12-27 · [NJ1 划分语法三档独选与合并](nj1_results.md) · [独立、联合和末加](../results/atg_e10_mixed/nj1/README.md)')
 insert(d/'results/README.md','atg_e10_mixed/sf1/README.md','- 2026-12-27 · [NJ1 N1 高收益、均衡与轻量档](atg_e10_mixed/nj1/README.md)')
 insert(results/'README.md','sf1/README.md','2026-12-27 · [NJ1 四项选表、组合、时间与逐点数据](nj1/README.md)')
 f=docs/'n_experiment_numbers.md';s=load0(f)
 assert len(get('register'))==1212
 safe(f,s.replace('**现行清单**','**现行清单**　[1,212 个 N 系列编号](../results/atg_e10_mixed/nj1/register.csv) · [NJ1 完全与子实验开关](../results/atg_e10_mixed/nj1/links.csv) · [报告](nj1_results.md)\n\nNJ1 沿用 987 个既有编号，新增 225 个 N1 编号。模组整合实验用 NJ1 短名，物理开关相同的组合按别名合并。切换新工程时以本轮模式表为准，旧登记项保留原工程编号。\n\n**截至 SF1 的清单**',1))
 a=['## 2026-12-27 · NJ1 四项划分冻结权值独选与合并','','主窗 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。追加窗 LB 为 BasketballDrill、Johnny，RA 为 BasketballDrill、PartyScene。各窗 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37，主窗及补窗各 290 模式，追加 218 模式。固定决策整数重放共 12,768 条，无补点。未做全帧。','','[身份与范围](results/atg_e10_mixed/nj1/README.md) · [逐点](results/atg_e10_mixed/nj1/points.csv) · [分量与直接参照](results/atg_e10_mixed/nj1/direct.csv) · [逐子项](results/atg_e10_mixed/nj1/per_task.csv)','','| 窗口 | 方法 | 配置 | 参考 | Y | U | V | 6∶1∶1 |','|---|---|---|---|---:|---:|---:|---:|']
 for q in get('direct'):
  if q['trial']in ['R-ALL','H-ALL','B-ALL','L-ALL','Pr-ALL','B56-ALL','L28-ALL']and (q['ref']=='Current'or q['ref']=='R-ALL'and q['trial']=='Pr-ALL'):
   a.append(row([panel[q['window']],q['trial'],q['cfg'],q['ref'],*[pc(q[k],5)for k in led.BD]]))
 insert(d/'TS_Predictor_Results_Ledger.md','## 2026-12-27 · SF1','\n'.join(a))
 put(root/'work/pubmarks.json',{str(q.relative_to(m)):sha(q)for q in tracked})
 put(root/'work/allow',''.join(str(f.relative_to(m))+'\n'for f in sorted(tracked)))
 for f in tracked:
  if f.suffix=='.md':
   for v in re.findall(r'\]\(([^)]+)\)',f.read_text()):
    if 'nj1/'in v or f==textfile or f.parent==out or 'nj1_results.md'in v:assert (f.parent/v).is_file(),(f,v)
 print('docs',len(tracked))
if __name__=='__main__':publish()
