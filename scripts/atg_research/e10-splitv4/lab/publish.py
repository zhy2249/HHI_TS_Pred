from query import *
payload=d/'results/atg_e10_mixed/n1v4'
docroot=d/'atg_e10_mixed'
catalog=[
 ('版本、输入和来源','catalog models programs changes size bvi_sources data'),
 ('采样和版本校验','samples test_trace fix shards'),
 ('模型结构和条件选择','banks selection sf_distinct field_usage'),
 ('局部统计和条件成本','resources stages zones'),
 ('独立、联合及增量','display overview best effects pairs increments increment_time'),
 ('等预算及其他位宽对照','widths width_summary'),
 ('曲线、分量与单点','summary curves points qp qp_mean history'),
 ('解码时间与波动','timing clock_points rounds jitter nearby paired_cpu'),
 ('重放、原生与重建','audit native recon reject compact')]
def store_file(p0,v):
 if p0.exists():assert p0.read_text()==v,p0
 else:put(p0,v)
def insert(f,anchor,what):
 dest=d/f;s=dest.read_text()
 assert s.count(anchor)==1
 if what not in s:put(dest,s.replace(anchor,what+'\n\n'+anchor))
def main():
 assert live and len(read('timings'))==4848
 allowed=[]
 for src,s in [('method','n1v4_method.md'),('results','n1v4_results.md')]:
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
 scope='2026-12-27　重训练 Current。BQMall 与 Johnny，LB_HIGH 32 帧均从 64 起，RA_HIGH 33 帧分别从 256 和 64 起，Johnny RA 为补充窗。QP 22、27、32、37，两片等权。BVI-DVC 独立拟合，100 个版本共 1,600 点，另有 16 个 Current 点和复用 ER1 的 96 个点。固定路径整数重放及逐帧原生解码哈希。无补点、无正式全帧。'
 def tab0(mm):
  return md(['版本','宏值','配置','Y','U','V','6∶1∶1','解码比'],[[prof(i),i,c,*[pct(bd(c,i,f=h))for h in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')],tr(clk(c,i))]for i in mm for c in cfgs])
 main_table=tab0([620,120,121,127,220,221,223,227,327,427,527])
 items=['# N1-V4　SplitFlag 预测及同预算量化数据',scope,
 '[实验设计与脚本需求交接](../../../atg_e10_mixed/n1v4_method.md) · [分析及取舍](../../../atg_e10_mixed/n1v4_results.md) · [前轮对照](../n1v3/README.md) · [ER1](../er1/README.md)',
 '## 数据索引',*links,
 '## 主要联合版本对 Current',main_table,'## 只改 SplitFlag 的基础背景对照',tab0([*range(100,108),*range(200,208)]),
 '## 查询方法',
 '在 models 中按模式编号查表。Q8 为 22 表八位，Q4 为 38 表四位，Q4fix 为同前 22 张表地址的四位，Q4w 为 44 表四位，Tree 为高容量 SF，Old 为冻结对照。B、N 仅改变 SF。ALL、SPV、SP 启用对应旧版其余三个头。新增 F 是残差与频率覆盖，H 是跨语法历史，A 是内部概率状态。后缀 B 为空集。',
 'catalog 给出输入 SHA-256、起点、参考点 PSNR、码流和日志来源。points 的 reference 指向同一输入。样本按片源划分，训练媒体与旧码流指纹见 bvi_sources。fix 记录顺序修正前后改变的 F 行数。计费仅使用修正后版本。samples 和 test_trace 中 residual 为邻边存在的 SF 数，包含存在但无残差的邻块。',
 'summary 记录全部直接参考对的两片等权 BD-rate，curves 逐片，qp 逐 QP 的直接码率差和单点替换敏感度，qp_mean 两片等权，history 列出 ER1 的对应点。Y/U/V 先分别计算，每片 6∶1∶1 加权。负数节码，header_free 是扣除实验标记后的敏感度。increments 单步直接增量，effects 展示分摊与先加后加，pairs 仅分解相对 Current 的百分点变化。',
 'widths 和 width_summary 的 equal 为等寻址加权重总字节，loss_at_22 为同地址，extra_tables 为四位 38 对 22，raw_equal 为等纯权重，from38to44 为四位 44 对 38。sf_distinct 与 field_usage 记录 SF 条件及其重复次数。resources 按 SF 评分和全部常规位摊销统计。stages 和 zones 仅作局部算术区间费用诊断。',
 '时间以独立 Current 为 100%。off 为宏 0，fallback 为通用程序读 Current，Slim8、Slim4 为 127、227 的单模型构建。每点固定核，正反向交替，逐点中位 CPU 秒数合计后相除。nearby 另列相邻参考交叉核验。native 只用于独立原生功能复核。未上传源码、权值、原始媒体、完整日志或工作簿。']
 store_file(payload/'README.md','\n\n'.join(items)+'\n');allowed.append(payload/'README.md')
 for f in allowed:
  if f.suffix=='.md':
   for key in re.findall(r'\]\(([^)]+)\)',f.read_text()):assert (f.parent/key.split('#')[0]).exists(),(f,key)
 for f,anchor,entry in [
  ('README.md','- 2026-12-27 · [N1-V3 划分五分支对照','- 2026-12-27 · [N1-V4 SplitFlag 的信息增量与等存储位宽](atg_e10_mixed/n1v4_results.md) · [方法](atg_e10_mixed/n1v4_method.md) · [数据](results/atg_e10_mixed/n1v4/README.md)'),
  ('atg_e10_mixed/README.md','2026-12-27 · [N1-V3 划分的独立与联合','2026-12-27 · [N1-V4 SplitFlag 的独立、联合与条件增量](n1v4_results.md) · [方法及交接](n1v4_method.md) · [结果](../results/atg_e10_mixed/n1v4/README.md)'),
  ('results/README.md','- [N1-V3 划分五分支、64 个模型','- [N1-V4 SplitFlag 的 100 个版本](atg_e10_mixed/n1v4/README.md) · [逐点](atg_e10_mixed/n1v4/points.csv) · [位宽](atg_e10_mixed/n1v4/widths.csv)'),
  ('results/atg_e10_mixed/README.md','2026-12-27 · [N1-V3 高容量与加性查表','2026-12-27 · [N1-V4 SplitFlag 三类输入与位宽对照](n1v4/README.md)'),
  ('TS_Predictor_Experiment_Log.md','## 2026-12-27 · N1-V3 划分五分支','## 2026-12-27 · N1-V4 SplitFlag 信息增量与位宽\n\n[设计](atg_e10_mixed/n1v4_method.md) · [分析](atg_e10_mixed/n1v4_results.md) · [数据](results/atg_e10_mixed/n1v4/README.md)。复用 137 条 BVI-DVC 训练流、16 条 Current 短窗，增加 F/H/A 三类输入。初测发现四叉决策先发的节点会遗漏 F，改为实际 SF 处读取并重采、重做相关拟合与最终核验。只比较修正后版本。按 SF 完整预算对齐 22 张八位和 38 张四位表，增加同地址及等权重对照。优先保留 F，冻结权值对历史依赖仍有等价化简空间。4,848 次原生解码计时含预热和插入基线。未做正式全帧。'),
  ('TS_Predictor_Results_Ledger.md','## 2026-12-27 · N1-V3 编码树划分','## 2026-12-27 · N1-V4 SplitFlag\n\n'+scope+'\n\n[全部组合](results/atg_e10_mixed/n1v4/display.csv) · [逐点](results/atg_e10_mixed/n1v4/points.csv) · [逐片](results/atg_e10_mixed/n1v4/curves.csv) · [逐 QP](results/atg_e10_mixed/n1v4/qp.csv) · [增量](results/atg_e10_mixed/n1v4/increments.csv) · [解码时间](results/atg_e10_mixed/n1v4/timing.csv) · [证据](results/atg_e10_mixed/n1v4/README.md)\n\n下表各项均对 Current。\n\n'+main_table)]:
  insert(f,anchor,entry);allowed.append(d/f)
 files=sorted(x.relative_to(d.parent.parent).as_posix()for x in allowed);assert len(files)==len(set(files))
 put(meta/'docs.json',files)
 log('allowed',len(files))
if __name__=='__main__':main()
