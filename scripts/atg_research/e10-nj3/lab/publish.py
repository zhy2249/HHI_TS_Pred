from report import *
base='b688138aad3d025643f8caaaa56eb6399faef875'
out=results/'nj3';textfile=docs/'nj3_results.md'
tracked=[]
def git(*args):return subprocess.check_output(['git','-C',str(m),*args])
def load0(f):return git('show',base+':'+str(f.relative_to(m))).decode()
marks=root/'work/pubmarks.json'
def safe(f,s):
 if f.exists():
  if f.parent==out or f==textfile:assert marks.exists()and rd(marks).get(str(f.relative_to(m)))==sha(f),f
  else:assert f.read_text()==load0(f)or(marks.exists()and rd(marks).get(str(f.relative_to(m)))==sha(f)),f
 s=s.rstrip()+'\n'
 if not f.exists()or f.parent==out or f==textfile:
  assert not re.search(r'/(?:home|mnt|tmp)/|[a-z]:\\|password\s*=|api[_-]?key\s*=|auth[_-]?token\s*=',s,re.I),f
  assert not any(x.endswith(' ') for x in s.splitlines()),f
 put(f,s);tracked.append(f)
 put(marks,{str(q.relative_to(m)):sha(q)for q in tracked}|({k:v for k,v in rd(marks).items()if k not in [str(p.relative_to(m))for p in tracked]}if marks.exists()else{}))
def publish():
 assert git('rev-parse','HEAD').decode().strip()==base and git('branch','--show-current').strip()==b'codex/atg-e10-mixed'
 assert not git('diff','--cached','--name-only')
 fns=('catalog register switch links modes cases points summary direct curves extended comparisons component marginal shares '
      'bvi locked develop dev_training final_training banks directions activity reach cells overlap examples diagnostics diagpoints factor '
      'native decode proof schedule cpu timing elapsed rounds jitter files changes repeat rebuild collector_check off packages binary '
      'equivalent merged_fields cpu_opt timing_opt elapsed_opt rounds_opt').split()
 for k in fns:
  f=tables/(k+'.csv');safe(out/f.name,f.read_text())
 h=(release/'NJ3.md').read_text().split('\n',1);assert '待核验'not in h[1]
 safe(textfile,h[0]+'\n\n[模式、表数与时间](../results/atg_e10_mixed/nj3/catalog.csv) · [分支及原登记号](../results/atg_e10_mixed/nj3/switch.csv) · [数据索引](../results/atg_e10_mixed/nj3/README.md) · [前一轮 NJ2](nj2_results.md)\n'+h[1])
 safe(out/'README.md',"""# NJ3　N2～N6 共享权值与实际开销

[技术报告](../../../atg_e10_mixed/nj3_results.md) · [N 系列登记](register.csv) · [454 种模式](catalog.csv) · [541 项逻辑开关](switch.csv)

### 查询入口

- [主结果](summary.csv)按模式、窗口及配置列出分量、6∶1∶1 和对原表直接增量。[直接比较](direct.csv)与[逐片分量](curves.csv)用 trial 对 ref，负 BD-rate 表示节码。窗口细分及帧内周期见[输入](cases.csv)。
- [逐 QP 明细](points.csv)共 26,496 项。固定 Current 编码决策，保持 PSNR，整数算术重放，包括 SPS 标识。ref_bits 和 ref_rate 为同一行的 Current 码量与 kbps。Y、U、V 是两端共同的 PSNR。digest 为重放流指纹，source 对应 Current。matched 标出与旧存档核对的记录。[重放核验](proof.csv)。
- [跨片扩展](extended.csv)的 LBC、LBE、LB7、RAC 是去重后的历史窗口子集。主窗与扩展包含共同工作点。[定向比较](comparisons.csv)、[单项与末加](component.csv)、[五族增量](marginal.csv)和[按所有加入次序分摊](shares.csv)。shares 是去标识的对数码率，正值为节省。
- [物理开关](modes.csv)和[逻辑名称](links.csv)随工程提供。其 n、weight_B 限 N2～N6。含原 N1 和 Q 的总表数及总权值看 catalog。原 N1 和 M30 各为 56 表、1,792 B，Q 为 150 表、5,952 B。单独使用某个子任务时各自计算涉及的表，合并不重复计费。
- [训练清单](bvi.csv)、[开发结果](develop.csv)、[冻结选择](locked.csv)、[开发参数](dev_training.csv)、[正式重拟合](final_training.csv)、[权值结构](banks.csv)、[方向](directions.csv)、[真实命中](reach.csv)、[逐表](cells.csv)、[任务对](overlap.csv)、[逐事件访存](activity.csv)及[两例](examples.csv)。bvi 中 part 为零基，component 从 1 起。程序与输入哈希随对应清单记录。
- [机制诊断](diagnostics.csv)中的 locked 固定最终地址及方向重估权值，abs 去符号，sign 去倍率，gate 固定零掩码，one 轮流独占。只用于主、补窗额外离线重放。36 个物理对照、1,152 个[诊断点](diagpoints.csv)及[直接效应](factor.csv)。与冻结版分开。
- [计时批次](schedule.csv)、[原始秒数](cpu.csv)、[时间汇总](timing.csv)、[逐点](elapsed.csv)、[轮间波动](rounds.csv)和[当前基线抖动](jitter.csv)。轮 0 为预热，old 前缀为 ER1 原程序。opt 另批[秒数](cpu_opt.csv)、[汇总](timing_opt.csv)、[逐点](elapsed_opt.csv)、[轮间](rounds_opt.csv)。[合并规则](merged_fields.csv)与[文件指纹](equivalent.csv)。
- [原生编码](native.csv)、[解码检查](decode.csv)、[宏关闭检查](off.csv)、[重复拟合](repeat.csv)、[独立采集](collector_check.csv)、[解包重新构建](rebuild.csv)、[程序大小](binary.csv)、[源码文件](files.csv)、[变化](changes.csv)及[独立包校验](packages.csv)。原始视频、码流、模型源码、训练数据及程序未写入文档仓库。
""")
 def insert(f,where,line):
  s=load0(f);k=s.rfind('\n',0,s.index(where))+1
  safe(f,s[:k]+line+'\n\n'+s[k:])
 insert(d/'README.md','atg_e10_mixed/nj2_results.md','- 2026-12-28 · [NJ3 共享权值扩展到 N2～N6](atg_e10_mixed/nj3_results.md) · [成绩与核验](results/atg_e10_mixed/nj3/README.md)')
 insert(docs/'README.md','nj2_results.md','2026-12-28 · [NJ3 五族多任务训练与回填](nj3_results.md) · [结果清单](../results/atg_e10_mixed/nj3/README.md)')
 insert(d/'results/README.md','atg_e10_mixed/nj2/README.md','- 2026-12-28 · [NJ3 五族独立、合开和回填](atg_e10_mixed/nj3/README.md)')
 insert(results/'README.md','nj2/README.md','2026-12-28 · [NJ3 多任务共表与等价路径](nj3/README.md)')
 f=docs/'n_experiment_numbers.md';s=load0(f)
 assert len(get('register'))==1753
 safe(f,s.replace('**现行清单**','**现行清单**　[1,753 个 N 系列编号](../results/atg_e10_mixed/nj3/register.csv) · [NJ3 开关与别名](../results/atg_e10_mixed/nj3/switch.csv) · [报告](nj3_results.md)\n\nNJ3 继承 1,470 个编号，新增 79 个完全实验及 204 个子实验。五族首选分别为 N2-全05、N3-全05、N4-全07、N5-全05、N6-全05。跨家族联合与回填使用 NJ3 短名。原权值身份沿用旧编号，当前工程开关请查 NJ3 开关表。\n\n**截至 NJ2 的清单**',1))
 text=['## 2026-12-28 · NJ3 五族有符号共享权值','','LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37。主窗 BQMall、Johnny，其他起点、帧内周期、类别汇总和程序身份见[本轮清单](results/atg_e10_mixed/nj3/README.md)。[输入](results/atg_e10_mixed/nj3/cases.csv) · [逐点](results/atg_e10_mixed/nj3/points.csv) · [逐序列](results/atg_e10_mixed/nj3/curves.csv) · [所有增量](results/atg_e10_mixed/nj3/direct.csv) · [独立诊断](results/atg_e10_mixed/nj3/factor.csv)。','','主窗和补窗各 16 点 × 454 模式，追加和扩展各 16 点 × 374 模式。固定路径整数算术重放 26,496 项，独立诊断 1,152 项。各曲线四点齐全，无补点。非正式全帧。下列为主窗七种单项与重要组合对 Current 或同范围原表的直接四点结果。','','| 版本 | 配置 | 对照 | Y | U | V | 6∶1∶1 |','|---|---|---|---:|---:|---:|---:|']
 names={'N5-S','N4-S','N2-S','N3-S','N6-S','N5-M','N4-M','R-45','S-45','M-45','R-5','S-5','P-5','R-F','S-only45_F','S-F','P-F','R-MF','S-MF','P-MF'}
 refs={q['name']:q['ref']for q in get('catalog')}
 for r in get('direct'):
  if r['window']=='main'and r['trial']in names and r['trial']!=r['ref']and r['ref']in ('Current',refs[r['trial']]):
   text.append(row([r['trial'],r['cfg'],r['ref'],*[pc(r[k],5)for k in led.BD]]))
 insert(d/'TS_Predictor_Results_Ledger.md','## 2026-12-27 · NJ2','\n'.join(text))
 put(root/'work/allow',''.join(str(q.relative_to(m))+'\n'for q in sorted(tracked)))
 for f in tracked:
  if f.suffix=='.md':
   for x in re.findall(r'\]\(([^)]+)\)',f.read_text()):
    if 'nj3/'in x or f==textfile or f.parent==out or 'nj3_results.md'in x:assert (f.parent/x).is_file(),(f,x)
 print('docs',len(tracked))
if __name__=='__main__':publish()
