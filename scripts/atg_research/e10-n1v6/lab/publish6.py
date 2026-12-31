from query import *
import io
payload=d/'results/atg_e10_mixed/n1v6'
docroot=d/'atg_e10_mixed'
catalog=[
 ('基准、构建及输入','catalog hold_catalog refstreams models binaries release changes bvi_sources data inputs'),
 ('训练与信息边界','dictionary shards teacher development field_use banks'),
 ('图和计算资源','maps structure work stages hold_work hold_stages'),
 ('五项独立和消融','display branches margins pairs effects interaction'),
 ('四种架构及位宽','architecture architecture_qp contrasts combined omit'),
 ('主窗各项结果','summary curves points qp qp_mean'),
 ('补充窗与追加复核','hold_display hold_contrasts hold_summary hold_curves hold_points hold_qp extra_summary extra_curves extra_points extra_qp'),
 ('解码计时','timing clock_points rounds jitter nearby paired sensitivity'),
 ('重放与原生核验','audit hold_audit extra_audit native native_release recon reject')]
def store_file(f,s):
 if f.exists():assert f.read_text()==s,f
 else:put(f,s)
def insert(f,key,what):
 dest=d/f;s=dest.read_text()
 assert s.count(key)==1
 if what not in s:put(dest,s.replace(key,what+'\n\n'+key))
def main():
 assert live and len(read('timings'))==3216 and len(read('extra_decode'))==80
 allowed=[]
 for src0,s in [('method','n1v6_method.md'),('results','n1v6_results.md')]:
  dest=docroot/s
  store_file(dest,(report/(src0+'.md')).read_text());allowed.append(dest)
 links=[]
 combos={(q['method'],q['reference'])for q in read('contrasts')+read('margins')}
 for title,units in catalog:
  links.append(title+'　'+' · '.join(f'[{x}]({x}.csv)'for x in units.split()))
  for x in units.split():
   path=(meta if x=='catalog'else tables)/(x+'.csv')
   a=rows(path);content=path.read_text()
   if x in ('curves','qp','qp_mean'):
    v=[t for t in a if t['reference']in('Current',name(31),name(19),name(27),name(23))or(t['candidate'],t['reference'])in combos]
    assert sum(t['reference']=='Current' for t in v)==sum(t['reference']=='Current'for t in a)
    f0=io.StringIO();w=csv.DictWriter(f0,list(v[0]),lineterminator='\n');w.writeheader();w.writerows(v);content=f0.getvalue()
   assert a and all(None not in r and None not in r.values()for r in a)and '/home/'not in content and '/mnt/'not in content
   dest=payload/path.name;store_file(dest,content);allowed.append(dest)
 scope='2026-12-27　重训练 Current。N1-V5 38P 为技术参照。N1 仅编码树划分。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37。各片分量独立积分，6∶1∶1，两片等权。固定路径整数重放与原生解码逐帧核验。主窗 BQMall 和 Johnny，LB 从 64 起，RA 分别从 256、64 起。49 个版本 784 个实验流，另有 16 个 Current 点。补充 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles（D 类），12 个模型加 5 个追加模型。无补点，无正式全帧。'
 def tab0(seq0):
  return md(['模式','组合','配置','Y','U','V','6∶1∶1','解码比'],[[i,name(i),c,*[pct(row(c,i)[f])for f in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')],tr(clk(c,i))]for i in seq0 for c in cfgs])
 main_table=tab0([31,35,38,27,23,34,37,19,11])
 sub=tab0([101,102,104,108,116,130,129,127,123,115,119])
 items=['# N1-V6　五项技术与参考标签图数据',scope,
 '[算法及交接单](../../../atg_e10_mixed/n1v6_method.md) · [分析与判断](../../../atg_e10_mixed/n1v6_results.md) · [前轮 38P](../n1v5/README.md)',
 '## 数据索引',*links,'## 主窗对 Current',main_table,'## 独立教师单开与删项对 Current',sub,'## 字段说明',
 'S 为空间结构与划分路径，F 为邻残差及频带，R 为参考结构，T 为参考纹理与运动，H 为历史与原概率扩展。公共基点 B 表示只用当前上下文和原概率行。模型名中的数字后缀表示每格标签的位数，所有权值始终四位。I 前缀为独立教师。详见 models、dictionary、banks。',
 '主窗 display 列出各版本对 Current 和指定背景的变化。summary 收录主窗全部直接比较。points 为主窗真实计费点和质量信息。curves、qp、qp_mean 在此保留所有对 Current、31、19、23、27 的直接比较与 contrasts、margins 所列步骤，其余配对明细在复算包。逐 QP 的 delta_pct 为原点码率变化，分量列及加权列只替换目标 QP，其余点使用所选参考。',
 'branches 记录单开、删项与重新加入。margins 每个分支在另外四项各子集的增量，effects 为分摊。interaction 为两项联合后的百分点差分。architecture 单列 8、4、2 位四角对照，combined 和 omit 为拟合外四片及留一片敏感度。主窗和补充窗口具有不同序列构成。',
 'hold 开头的表是补充窗。extra 复用相同窗口，并追加 11、115、119、123、127 五个版本，不能把其中重复的参考点当成新增内容。补充及追加不计时，不混入主窗统计。',
 'timing 以独立 Current 为 100%，vs_v5 为相对 V5 普通版 38P。31 号使用相同权值并重新构建，同一标识成本。程序按每点固定核交替执行，先取点中位数，再按配置合计求比。clock_points、rounds、nearby、paired 分别列出逐点、逐轮、相邻参考和共同轮等口径。',
 'maps 是实际存储布局与单元测试，payload 不含 40 B 的对象头。structure 为编译器核验的实际类型大小。stages、work 中正 bit 代表局部区间费用下降。固定模型、程序和图载荷分开。原始媒体、码流、训练权值、可执行文件、完整日志和工作簿未上传。']
 store_file(payload/'README.md','\n\n'.join(items)+'\n');allowed.append(payload/'README.md')
 for f in allowed:
  if f.suffix=='.md':
   for key in re.findall(r'\]\(([^)]+)\)',f.read_text()):assert (f.parent/key.split('#')[0]).exists(),(f,key)
 for f,key,entry in [
  ('README.md','- 2026-12-27 · [N1-V5 原组 3 的 56','- 2026-12-27 · [N1-V6 五项划分技术与参考标签压缩](atg_e10_mixed/n1v6_results.md) · [方法](atg_e10_mixed/n1v6_method.md) · [数据](results/atg_e10_mixed/n1v6/README.md)'),
  ('atg_e10_mixed/README.md','2026-12-27 · [N1-V5 划分族特征','2026-12-27 · [N1-V6 五项分支及参考图预算](n1v6_results.md) · [方法及交接](n1v6_method.md) · [结果](../results/atg_e10_mixed/n1v6/README.md)'),
  ('results/README.md','- [N1-V5 56 张四位表','- [N1-V6 五项划分技术与四种时域架构](atg_e10_mixed/n1v6/README.md) · [消融](atg_e10_mixed/n1v6/branches.csv) · [标签图](atg_e10_mixed/n1v6/maps.csv)'),
  ('results/atg_e10_mixed/README.md','2026-12-27 · [N1-V5 原版与 BVI','2026-12-27 · [N1-V6 固定 56 张表的子集对照和标签图压缩](n1v6/README.md)'),
  ('TS_Predictor_Experiment_Log.md','## 2026-12-27 · N1-V5 原组 3 的 56','## 2026-12-27 · N1-V6 五分支划分对照与标签位宽\n\n[方法](atg_e10_mixed/n1v6_method.md) · [结论](atg_e10_mixed/n1v6_results.md) · [数据](results/atg_e10_mixed/n1v6/README.md)。按 38P 预算重新拟合五项技术、全部子集与逐一删除，补做受限教师。完整全开复现原权值。用真实图存储验证 8/4/2/0 位结构，比较有无纹理运动时的不同价值。主机内存压力曾引起中断，已核验有效检查点。补充试验使用另 16 条存量短流，未启动正式全帧。'),
  ('TS_Predictor_Results_Ledger.md','## 2026-12-27 · N1-V5 原组 3 划分族','## 2026-12-27 · N1-V6 五项技术与参考图位宽\n\n'+scope+'\n\n[逐版本](results/atg_e10_mixed/n1v6/display.csv) · [逐点](results/atg_e10_mixed/n1v6/points.csv) · [逐片](results/atg_e10_mixed/n1v6/curves.csv) · [逐 QP](results/atg_e10_mixed/n1v6/qp.csv) · [补充点](results/atg_e10_mixed/n1v6/hold_points.csv) · [追加复核](results/atg_e10_mixed/n1v6/extra_points.csv) · [计时](results/atg_e10_mixed/n1v6/timing.csv) · [来源及完整性](results/atg_e10_mixed/n1v6/README.md)\n\n主窗架构与标签位宽，各项对 Current。\n\n'+main_table+'\n\n独立教师单开及删项，各项对 Current。前缀 I 表示输入受限的教师。\n\n'+sub)]:
  insert(f,key,entry);allowed.append(d/f)
 files=sorted(x.relative_to(d.parent.parent).as_posix()for x in allowed);assert len(files)==len(set(files))
 put(meta/'docs.json',files);log('allowed',len(files))
if __name__=='__main__':main()
