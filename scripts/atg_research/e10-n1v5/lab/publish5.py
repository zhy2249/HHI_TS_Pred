from query import *
import io
payload=d/'results/atg_e10_mixed/n1v5'
docroot=d/'atg_e10_mixed'
catalog=[
 ('输入与工程','catalog models binaries release changes bvi_sources data capture integrity'),
 ('训练与寻址','banks steps fields uses development development2 development3 weight_share layout'),
 ('局部费用和共享','stages operations shared shared_detail'),
 ('主窗','display contrasts summary curves points qp qp_mean prior'),
 ('补充窗','hold_catalog hold_summary hold_curves hold_points hold_qp'),
 ('原 M1 拟合内','extra_summary extra_curves extra_points extra_qp'),
 ('跨范围查询','validation combined omit'),
 ('时间','timing clock_points rounds jitter nearby paired'),
 ('一致性','audit audit31 m1streams native recon reject')]
def store_file(f,s):
 if f.exists():assert f.read_text()==s,f
 else:put(f,s)
def insert(f,anchor,what):
 dest=d/f;s=dest.read_text()
 assert s.count(anchor)==1
 if what not in s:put(dest,s.replace(anchor,what+'\n\n'+anchor))
def main():
 assert live and len(read('timings'))==3728
 allowed=[]
 for src0,s in [('method','n1v5_method.md'),('results','n1v5_results.md')]:
  dest=docroot/s
  store_file(dest,(report/(src0+'.md')).read_text());allowed.append(dest)
 links=[]
 combos={(q['method'],q['baseline'])for q in read('contrasts')}
 for title,units in catalog:
  links.append(title+'　'+' · '.join(f'[{x}]({x}.csv)'for x in units.split()))
  for x in units.split():
   path=(meta if x=='catalog'else tables)/(x+'.csv')
   a=rows(path);content=path.read_text()
   if x in ('curves','qp','qp_mean'):
    v=[t for t in a if t['reference']in('Current','M1','R1','V4_427')or(t['candidate'],t['reference'])in combos]
    assert sum(t['reference']=='Current' for t in v)==sum(t['reference']=='Current'for t in a)
    f0=io.StringIO();w=csv.DictWriter(f0,list(v[0]),lineterminator='\n');w.writeheader();w.writerows(v);content=f0.getvalue()
   assert a and all(None not in r and None not in r.values()for r in a)and '/home/'not in content and '/mnt/'not in content
   dest=payload/path.name;store_file(dest,content);allowed.append(dest)
 scope='2026-12-27　重训练 Current。N1 仅编码树划分。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37。每片各分量独立积分，6∶1∶1，两片等权。固定路径整数重放与原生解码逐帧核验。主窗 BQMall、Johnny，LB 从 64 起，RA 分别从 256、64 起。50 个实验标识，21 和 30 参数相同。补充窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles（D 类）。另列 16 个与原 M1 拟合重叠的对照点。无补点，无正式全帧。'
 def tab0(mm):
  ar=[]
  for i in mm:
   for c in cfgs:
    ar.append([{-2:'Original 原组 3 单开',1:'01 同权值专用实现'}.get(i,name(i)),c,*[pct(bd(c,1 if i==-2 else i,f=h))for h in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')],tr(clk(c,i))])
  return md(['版本','配置','Y','U','V','6∶1∶1','解码比'],ar)
 main_table=tab0([-2,1,3,9,21,-4,-6,-5,-7])
 sub=md(['范围','版本','配置','Y','U','V','6∶1∶1'],[[{'hold':'补充','old_fit':'旧版拟合内'}[q['set']],q['method'],q['cfg'],*[pct(q[x])for x in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')]] for q in read('validation')if q['set']!='main'and q['mode']in ('1','3','38')])
 items=['# N1-V5　56 张划分表的训练与实现对照数据',scope,
 '[方法与脚本交接](../../../atg_e10_mixed/n1v5_method.md) · [结果与选择](../../../atg_e10_mixed/n1v5_results.md) · [历史清单](../partition.csv) · [N1-V4](../n1v4/README.md)',
 '## 数据索引',*links,'## 主窗对 Current',main_table,'## 其他窗口对 Current',sub,'## 如何查表',
 '01、02、03 为原 M1 及 ER1 的两条固定结构复训对照。新编号仅标明本轮实现。模型 01 的码流还原为 0xDC01 时与 MA1-G3_A1 逐字节一致。Original 指原程序，M1 指等价的 01 专用重构。38P / 45P 与 38C / 45C 分别为普通与紧凑发布工程，38 与 45 为对象单独链接的研究程序。相同编号保留相同码流。',
 '主窗 display 查各模式对 Current、M1、R1、V4 的结果。summary 收录全部直接比较。points 记录实测码量、去哈希计费、分量 PSNR、参考及目标摘要。prior 为复用 V4 数据。curves、qp、qp_mean 在这里保留所有对 Current、M1、R1、V4_427 以及 contrasts 列出的直接比较，所有组合明细保留在本地复算包。qp 的直接码率与单点替换 BD 分列，后者只替换目标 QP，其余点采用同一参考。',
 'hold 为双方拟合区间外的补充样本，extra 为原 M1 拟合内的样本。validation 分三批列出。combined 只对主窗与补充窗按配置内四片等权。不同配置的片名不一致。extra 不并入 combined。两组补充试验不计时。',
 '模型字段使用见 uses 和 banks，group 是用途分类。shared 统计后 26 张表同一位置至少由两类语法访问的比例。stages 正的局部 bit 表示从整数区间宽度计算得到的费用减少。它不含封装和终止。资源计算中的固定表含权值与映射，不含编译进代码的判断和动态标签图。',
 'timing 为主窗的中位 CPU 秒数合计之比，vs_m1 指对原 MA1-G3_A1 的直接百分比。clock_points、rounds、nearby 及 paired 提供逐点、逐轮、相邻参考和共同轮次的核查。原始视频、码流、训练矩阵、可执行文件与工作簿均未上传。']
 store_file(payload/'README.md','\n\n'.join(items)+'\n');allowed.append(payload/'README.md')
 for f in allowed:
  if f.suffix=='.md':
   for key in re.findall(r'\]\(([^)]+)\)',f.read_text()):assert (f.parent/key.split('#')[0]).exists(),(f,key)
 for f,anchor,entry in [
  ('README.md','- 2026-12-27 · [N1-V4 SplitFlag 的信息增量','- 2026-12-27 · [N1-V5 原组 3 的 56 张表与独立重训](atg_e10_mixed/n1v5_results.md) · [方案](atg_e10_mixed/n1v5_method.md) · [数据](results/atg_e10_mixed/n1v5/README.md)'),
  ('atg_e10_mixed/README.md','2026-12-27 · [N1-V4 SplitFlag 的独立','2026-12-27 · [N1-V5 划分族特征、训练、共享与位宽](n1v5_results.md) · [方法及交接](n1v5_method.md) · [结果](../results/atg_e10_mixed/n1v5/README.md)'),
  ('results/README.md','- [N1-V4 SplitFlag 的 100 个版本','- [N1-V5 56 张四位表](atg_e10_mixed/n1v5/README.md) · [三组窗口](atg_e10_mixed/n1v5/validation.csv) · [解码](atg_e10_mixed/n1v5/timing.csv)'),
  ('results/atg_e10_mixed/README.md','2026-12-27 · [N1-V4 SplitFlag 三类输入','2026-12-27 · [N1-V5 原版与 BVI-DVC 独立训练的划分族对照](n1v5/README.md)'),
  ('TS_Predictor_Experiment_Log.md','## 2026-12-27 · N1-V4 SplitFlag 信息增量','## 2026-12-27 · N1-V5 原组 3 的 56 张划分表\n\n[设计](atg_e10_mixed/n1v5_method.md) · [分析](atg_e10_mixed/n1v5_results.md) · [数据](results/atg_e10_mixed/n1v5/README.md)。按原组 3 的 30＋26 表预算，在 137 条 BVI-DVC 流重新选择地址和回拟权值。旧 M1 权值、历史从零及 BVI 固定结构的对照均复现。首批后追加按原流计费加权。38 与 45 冻结后复查其他时间位置。与旧训练重叠的 16 点另列。38 相对同源重训在两个拟合外窗口集合共 32 点全部节码，补充 RA 对 M1 有轻微回退。环境重启后核验矩阵、标签和采集完整性再续跑。未启动正式全帧。'),
  ('TS_Predictor_Results_Ledger.md','## 2026-12-27 · N1-V4 SplitFlag','## 2026-12-27 · N1-V5 原组 3 划分族独立重训\n\n'+scope+'\n\n[组合](results/atg_e10_mixed/n1v5/display.csv) · [逐点](results/atg_e10_mixed/n1v5/points.csv) · [逐片](results/atg_e10_mixed/n1v5/curves.csv) · [逐 QP](results/atg_e10_mixed/n1v5/qp.csv) · [补充](results/atg_e10_mixed/n1v5/hold_points.csv) · [旧拟合内](results/atg_e10_mixed/n1v5/extra_points.csv) · [解码时间](results/atg_e10_mixed/n1v5/timing.csv) · [证据](results/atg_e10_mixed/n1v5/README.md)\n\n主窗各项均对 Current。P 与 C 为同参数普通和紧凑发布工程。\n\n'+main_table+'\n\n其他窗对 Current。未测时间。\n\n'+sub)]:
  insert(f,anchor,entry);allowed.append(d/f)
 files=sorted(x.relative_to(d.parent.parent).as_posix()for x in allowed);assert len(files)==len(set(files))
 put(meta/'docs.json',files)
 log('allowed',len(files))
if __name__=='__main__':main()
