from report import *
base='bcc6c86b00c072021b4115cf23b0a42d0d627ddb'
out=R/'fd2';textfile=d/'atg_e10_mixed/fd2_results.md'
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
def make():
 assert git('rev-parse','HEAD').decode().strip()==base and git('branch','--show-current').strip()==b'codex/atg-e10-mixed'
 assert not git('diff','--cached','--name-only')
 files=('all_catalog all_modes archives register versions frozen main_cases hold_cases aligned changes code x7_changes x7_code off '
        'tasks subgroups parts choices margins x5_effect routes fold mix cost usage '
        'direct curves points hold_direct hold_curves hold_detail hold_check native prefix '
        'cpu cpu0 cpu1 elapsed0 elapsed_clean elapsed1 time0 time_clean time1 variation '
        'x7_mode x7_points x7_curves x7_direct x7_native x7_check x7_cost x7_time x7_cpu x7_elapsed').split()
 assert len(get('x7_time'))==6 and len(get('all_catalog'))==211
 for k in files:
  f=tables/(k+'.csv')
  s=f.read_text()
  if k=='usage':s='\n'.join(a.rstrip()for a in s.splitlines())+'\n'
  safe(out/f.name,s)
 h=(release/'FD2-R1.md').read_text().split('\n',1)
 safe(textfile,h[0]+'\n\n[211 种模式](../results/atg_e10_mixed/fd2/all_catalog.csv) · [60 个细项单开](../results/atg_e10_mixed/fd2/subgroups.csv) · [数据与定义](../results/atg_e10_mixed/fd2/README.md) · [ER1 拟合条件](er1_method.md) · [FD1 原表拆解](fd1_results.md)\n'+h[1])
 safe(out/'README.md',"""# FD2 · R1 冻结权值拆分结果

[报告与交接](../../../atg_e10_mixed/fd2_results.md) · [211 个模式](all_catalog.csv) · [编码选择及身份](all_modes.csv) · [累计 859 个族内版本](register.csv)

## 数据范围

- [主窗](main_cases.csv) 与 [补窗](hold_cases.csv) 分别 16 条重训练 Current。LB_HIGH 32 帧，RA_HIGH 33 帧，QP22、27、32、37。主窗 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。主、补各配置两片分别等权。均为既有片段。没有补点。
- [三套冻结权值](frozen.csv) 及 [既有 ER1 参考点](../er1/points.csv)。首批 210 个版本，主窗 3,360 点，补窗 3,360 点。[首批配置](versions.csv) 和 [跨来源别名](routes.csv) 中 route 按文本解释，前 20 位按 N1～N6 的 4、3、3、3、4、3 项排列，最后一位是 Q。0 对应 Current，其余 1、2、3 对应 A、B、C。选路不按片或配置切换。
- [主窗逐点](points.csv) · [逐片](curves.csv) · [直接比较](direct.csv) · [补窗逐点](hold_detail.csv) · [逐片](hold_curves.csv) · [直接比较](hold_direct.csv)。以 id 或 trial、ref、cfg、seq 和 case 关联。bits 是计费比特，rate 是 kbit/s，ref_ 为重训练 Current。固定决策重放，候选和 Current 共用 Y/U/V PSNR。source、digest 是原始及候选流 SHA-256。按项目的 ts_results_ledger.sequence_result 先分量 PCHIP，再按 6∶1∶1 加权。wins 按比特更少的 QP 个数计。no_signal 为剔除实验身份信令的诊断值。百分数字段 1 表示 1%。
- [追加版本](x7_mode.csv) 在观察主窗和补窗后提出，单独登记 32 个点。参见 [逐点](x7_points.csv)、[逐片](x7_curves.csv)、[直接比较](x7_direct.csv)。window 中 main 与 hold 分别标记两套窗口。parent 对应 C 六项的码流指纹。所有性能结果均为短窗。
- [整族 18 项](tasks.csv) · [细项 60 个单开](subgroups.csv) · [单开和去一](parts.csv) · [672 个条件增量](margins.csv) · [来源选择](choices.csv) · [整族与细项跨片](fold.csv) · [交叉方案](mix.csv) · [X5 的六项去一](x5_effect.csv)。末加为开启版本直接对缺失该项的参考，drop 反向。fold 中 F、S 分别表示整族、细项，选型片和评价片互换。
- [事件对齐](aligned.csv) · [逐点逻辑读数](usage.csv) · [主窗查表](cost.csv) · [X7 查表](x7_cost.csv)。usage 的 atom 为 0 至 19，20 为 Q。权重按实际命中的表号去重，未包含索引、阈值、侧信息和代码。usage 的 changed 与 feedback 为原始来源记录，评估混合路由时按实际事件重新推进 W1。
- [主窗计时索引](cpu.csv) · [原分组 ER1 计时](../er1/clock_points.csv) · [统一构建联合版](time_clean.csv) · [逐点](elapsed_clean.csv) · [单开](time1.csv) · [逐点](elapsed1.csv) · [参考离散](variation.csv)。联合版第 1 轮包含 QP32 写出重建，主比较统一保留第 2～4 轮。[四轮原数](time0.csv) · [四轮逐点](elapsed0.csv) · [逐次联合版](cpu0.csv) · [逐次细项](cpu1.csv)。预热 round 为 0。扩展构建另列 [同程序复测](x7_time.csv)、[逐点](x7_elapsed.csv)、[逐次](x7_cpu.csv)。没有计时的版本留空。
- [首批前缀解码](prefix.csv) · [补窗解码](hold_check.csv) · [原生短验](native.csv) · [X7 补窗解码](x7_check.csv) · [X7 原生短验](x7_native.csv) · [基版宏 0 编译单元检查](off.csv)。原生编码仅 RaceHorsesC 128×128 QP37 的 LB 5 帧和 RA 41 帧。程序与码流用哈希标识。完整默认构建通过。无正式全帧测试。
- [首版变更](changes.csv) · [首版源码指纹](code.csv) · [新增模式变更](x7_changes.csv) · [扩展源码指纹](x7_code.csv) · [交付文件核验值](archives.csv)。仓库仅保存说明和派生数据。可独立构建代码和本地复算程序单独交付。
""")
 def inject(f,flag,value):
  s=load0(f);where=s.index(flag);i=s.rfind('\n',0,where)+1
  if f.name=='TS_Predictor_Results_Ledger.md':s=s.replace('最后更新于 2026-12-26。','最后更新于 2026-12-27。',1)
  safe(f,s[:i]+value+'\n\n'+s[i:])
 inject(d/'README.md','atg_e10_mixed/fd1_results.md','- 2026-12-27 · [FD2 冻结 R1 的六项、20 个细项与交叉测试](atg_e10_mixed/fd2_results.md) · [211 种模式](results/atg_e10_mixed/fd2/README.md)')
 inject(d/'atg_e10_mixed/README.md','fd1_results.md','2026-12-27 · [FD2 R1 六项与交叉](fd2_results.md) · [首批 210 个模式和 X7 后验补测](../results/atg_e10_mixed/fd2/README.md)')
 inject(d/'results/README.md','atg_e10_mixed/fd1/README.md','- 2026-12-27 · [FD2 R1 冻结权值拆分，211 模式](atg_e10_mixed/fd2/README.md)')
 inject(R/'README.md','fd1/README.md','2026-12-27 · [FD2 R1 三套权值六项细分与交叉](fd2/README.md)')
 f=d/'atg_e10_mixed/n_experiment_numbers.md'
 s=load0(f).replace('**现行清单**','**截至 NL1 的清单**',1)
 safe(f,s.replace('\n\n','\n\n**本轮清单**　[859 个族内版本](../results/atg_e10_mixed/fd2/register.csv) · [FD2 的 211 个宏值和计时](../results/atg_e10_mixed/fd2/all_catalog.csv) · [详细报告](fd2_results.md)\n\n保留前 685 个编号。FD2 新增 18 个整族、60 个单开、60 个去一、36 个局部组合，均沿用同任务同用途编号。其余 37 个对照、跨任务组合与完整模型独立用 FD2 短名。原始选路与别名另见 [选路清单](../results/atg_e10_mixed/fd2/routes.csv)，X7 后验补测为 211。\n\n',1))
 a=['## 2026-12-27 · FD2 冻结 R1 的六项与细项测试','','主窗为 BQMall、Johnny，补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。LB_HIGH 32 帧、RA_HIGH 33 帧，各 QP22、27、32、37。冻结权值 210 模式与另列的后验 X7 共 6,752 个整数重放点，均有四点，无补值。原生短验为 X3、X5、X7 各 LB 5 帧、RA 41 帧的 128×128 片段。未做正式全帧。','','[211 模式与来源](results/atg_e10_mixed/fd2/README.md) · [主窗明细](results/atg_e10_mixed/fd2/points.csv) · [补窗明细](results/atg_e10_mixed/fd2/hold_detail.csv) · [X7 明细](results/atg_e10_mixed/fd2/x7_points.csv)','','| 窗口 | 模式 | 配置 | 参考 | Y | U | V | 6∶1∶1 |','|---|---|---|---|---:|---:|---:|---:|']
 for w,tab in [('main','direct'),('hold','hold_direct')]:
  for z in get(tab)+[q for q in get('x7_direct')if q['window']==w]:
   if z['ref']=='Current' and z['trial'] in ('A-六项','B-六项','C-六项','X3','X5','X7'):
    a.append(row(['主窗'if w=='main'else '补窗',z['trial'],z['cfg'],z['ref'],*[pc(z[n]) for n in metrics]]))
 inject(d/'TS_Predictor_Results_Ledger.md','## 2026-12-27 · FD1','\n'.join(a))
 put(root/'work/pubmarks.json',{str(q.relative_to(m)):sha(q)for q in tracked})
 put(root/'work/allow',''.join(str(f.relative_to(m))+'\n' for f in sorted(tracked)))
 for f in tracked:
  if f.suffix=='.md':
   for x in re.findall(r'\]\(([^)]+)\)',f.read_text()):
    if 'fd2/'in x or f==textfile or f.parent==out or 'fd2_results.md'in x:assert (f.parent/x).is_file(),(f,x)
 print('docs',len(tracked))
if __name__=='__main__':make()
