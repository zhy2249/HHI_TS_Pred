from query import *
payload=d/'results/atg_e10_mixed/n4v2'
docroot=d/'atg_e10_mixed'
catalog=[
 ('版本、输入和来源','catalog catalog_models programs changes size bvi_sources data'),
 ('模型结构及选址','banks candidates resources symbols'),
 ('独立、联合及增量','display overview focus best effects pairs increments increment_time'),
 ('曲线、分量与单点','summary curves points qp qp_mean history'),
 ('时间与波动','timing clock_points rounds jitter nearby'),
 ('重放、原生与重建','audit native full_recon reject compact')]
def store_file(p0,v):
 if p0.exists():assert p0.read_text()==v,p0
 else:put(p0,v)
def insert(f,anchor,what):
 dest=d/f;s=dest.read_text()
 assert s.count(anchor)==1
 if what not in s:put(dest,s.replace(anchor,what+'\n\n'+anchor))
def main():
 assert live and len(read('timings'))==3536
 allowed=[]
 for src,s in [('method','n4v2_method.md'),('results','n4v2_results.md')]:
  dest=docroot/s
  store_file(dest,(report/(src+'.md')).read_text());allowed.append(dest)
 links=[]
 for title,units in catalog:
  links.append(title+'　'+' · '.join(f'[{x}]({x}.csv)'for x in units.split()))
  for x in units.split():
   path=(meta if x=='catalog'else tables)/(x+'.csv')
   content=path.read_text();a=rows(path)
   assert a and all(None not in r and None not in r.values()for r in a)and '/home/'not in content and '/mnt/'not in content
   dest=payload/path.name;store_file(dest,content);allowed.append(dest)
 scope='2026-12-26　原始重训练 Current。BQMall 与 Johnny，LB_HIGH 32 帧各从 64 起，RA_HIGH 33 帧分别从 256 和 64 起，QP 22、27、32、37，两片等权。H、L 各 31 个非空子集和公共条件对照，共 64 个候选、1,024 点。固定路径整数重放及普通解码逐帧哈希。另复用前轮同窗点。无补点、无正式全帧。'
 def tab0(mm):
  return md(['版本','宏值','配置','Y','U','V','6∶1∶1','解码比'],[[prof(i),i,c,*[pct(bd(c,prof(i),field=h))for h in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')],tshow(clock(c,prof(i)))]for i in mm for c in cfgs])
 main_table=tab0([5,7,31,37,39,63])
 items=['# N4-V2　末非零系数位置研究数据',scope,
 '[实验设计与脚本需求交接](../../../atg_e10_mixed/n4v2_method.md) · [分析及取舍](../../../atg_e10_mixed/n4v2_results.md) · [前轮 NX](../nx/README.md) · [ER1 对照](../er1/README.md)',
 '## 数据索引',*links,
 '## 主要联合版本对 Current',main_table,'## 单项版本与公共条件模型对 Current',tab0([num(v,m)for v in variants for m in (1,2,4,8,16,32)]),
 '## 查询方法',
 'H 为高容量，L 为独立加性查表。F、O、C、T、P 对应邻域频率覆盖、方向、两轴关联、变换结构和当前轴进度。位值依次为 1、2、4、8、16。研究版编码器通过 JVET_BJUT_ATG_N4 控制。0 为 Current，H 取非空掩码，L 取非空掩码加 32。32 和 64 只包含各自的公共条件。标识为 0x8F00 加宏值。独立版只包含 63。程序读取的实际选择以 SPS 标识为准。',
 'display 按配置各列 64 项，overview 按模型合并两配置。均值以 Current 为比较对象。summary 有 candidate 和 reference 两个独立字段，标识对比的方向。curves 逐片逐分量。points 是当前窗口和对应原始码流点的 kb/s 和共同 PSNR，history 来自已核验的 NX 与 ER1。qp 和 qp_mean 只替换目标 QP 对应的一点，再积分其余三点不变的曲线。header_free 去掉实验标识，不能替代实际计费。',
 'effects 中 independent 直接对 Current，C 与 E 两列分别是 BQMall 和 Johnny 的单片 BD-rate。last 为全开直接对其余四项。shapley_pp 以百分点分摊全开对 Current。increments 按每项各 16 种背景列出增量。空集以 Current 为参考，B 另作控制。increment_time 含同一对照的 CPU 时间差及时间比。pairs 逐对查看覆盖重复与互补关系，interaction_pp 已减去公共基线的重复影响。best 在同组片名上按分支数选择，不作独立泛化。',
 'resources 的判断与读取按树内节点或六位查表定义，目标分母只包含族 10 的常规位，总分母含全部语法常规位。symbols 用整数区间局部费用分析 X、Y 和尾部。size 报告完整研究版、独立查表版和两种参考的二进制数据。源码明细不含其他实验权值的上传。',
 '时间列以独立 Current 为 100%。off 为关闭宏构建，fallback 为研究程序读取 Current，Slim63 为相同 L 全开码流的独立程序。各输入用同一核正反向执行，逐点中位 CPU 秒数在同配置合计后取比。nearby 单列相邻基线的交叉核验。原始视频、码流、编译程序、训练样本及工作簿不随文档提交。']
 store_file(payload/'README.md','\n\n'.join(items)+'\n');allowed.append(payload/'README.md')
 for f in allowed:
  if f.suffix=='.md':
   for key in re.findall(r'\]\(([^)]+)\)',f.read_text()):assert (f.parent/key.split('#')[0]).exists(),(f,key)
 for f,anchor,entry in [
  ('README.md','- 2026-12-26 · [ER1 原表复训','- 2026-12-26 · [N4-V2 末位置五分支对照](atg_e10_mixed/n4v2_results.md) · [方法](atg_e10_mixed/n4v2_method.md) · [数据](results/atg_e10_mixed/n4v2/README.md)'),
  ('atg_e10_mixed/README.md','2026-12-26 · [ER1 原三组','2026-12-26 · [N4-V2 末位置的独立与联合收益](n4v2_results.md) · [方法及交接](n4v2_method.md) · [结果](../results/atg_e10_mixed/n4v2/README.md)'),
  ('results/README.md','- [ER1 固定表与开放模型','- [N4-V2 末位置五分支、64 个模型](atg_e10_mixed/n4v2/README.md) · [逐点](atg_e10_mixed/n4v2/points.csv) · [增量](atg_e10_mixed/n4v2/increment_time.csv)'),
  ('results/atg_e10_mixed/README.md','2026-12-26 · [ER1 固定结构','2026-12-26 · [N4-V2 高容量与加性查表分支对照](n4v2/README.md)'),
  ('TS_Predictor_Experiment_Log.md','## 2026-12-26 · ER1 三组复训','## 2026-12-26 · N4-V2 末位置五分支\n\n[设计](atg_e10_mixed/n4v2_method.md) · [分析](atg_e10_mixed/n4v2_results.md) · [数据](results/atg_e10_mixed/n4v2/README.md)。复用 BVI-DVC 的 137 条训练码流，扩展邻域频率与方向，分开计量横纵关联和轴内进度。分别完成高容量和加性表的全子集拟合，每个输入核验完整候选码流，另做 3,536 次交替计时及独立表程序比较。F 是最强单项，FC 为双项优先组合。没有进行正式全帧测试。'),
  ('TS_Predictor_Results_Ledger.md','## 2026-12-26 · ER1 固定表','## 2026-12-26 · N4-V2 末非零位置\n\n'+scope+'\n\n[全部组合](results/atg_e10_mixed/n4v2/display.csv) · [逐点](results/atg_e10_mixed/n4v2/points.csv) · [逐片](results/atg_e10_mixed/n4v2/curves.csv) · [逐 QP](results/atg_e10_mixed/n4v2/qp.csv) · [增量](results/atg_e10_mixed/n4v2/increments.csv) · [解码时间](results/atg_e10_mixed/n4v2/timing.csv) · [证据](results/atg_e10_mixed/n4v2/README.md)\n\n下表各项均对 Current。\n\n'+main_table)]:
  insert(f,anchor,entry);allowed.append(d/f)
 files=sorted(x.relative_to(d.parent.parent).as_posix()for x in allowed);assert len(files)==len(set(files))
 put(meta/'docs.json',files)
 log('allowed',len(files))
if __name__=='__main__':main()
